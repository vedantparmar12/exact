"""
FsExplorer Agent for filesystem exploration using Azure OpenAI.

This module contains the agent that interacts with the Azure OpenAI API
to make decisions about filesystem exploration actions.
"""

import os
import json
from pathlib import Path
from typing import Callable, Any, cast
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

# Load .env file from project root
_env_path = Path(__file__).parent.parent.parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)

from .models import Action, ActionType, ToolCallAction, Tools
from .fs import (
    read_file,
    grep_file_content,
    glob_paths,
    scan_folder,
    preview_file,
    parse_file,
)


# =============================================================================
# Token Usage Tracking
# =============================================================================

# Azure OpenAI GPT-4 pricing (per million tokens)
# Prices may vary by region - these are approximate
AZURE_GPT4_INPUT_COST_PER_MILLION = 10.0
AZURE_GPT4_OUTPUT_COST_PER_MILLION = 30.0


@dataclass
class TokenUsage:
    """
    Track token usage and costs across the session.

    Maintains running totals of API calls, token counts, and provides
    cost estimates based on Azure OpenAI pricing.
    """

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    api_calls: int = 0

    # Track content sizes
    tool_result_chars: int = 0
    documents_parsed: int = 0
    documents_scanned: int = 0

    def add_api_call(self, prompt_tokens: int, completion_tokens: int) -> None:
        """Record token usage from an API call."""
        self.prompt_tokens += prompt_tokens
        self.completion_tokens += completion_tokens
        self.total_tokens += prompt_tokens + completion_tokens
        self.api_calls += 1

    def add_tool_result(self, result: str, tool_name: str) -> None:
        """Record metrics from a tool execution."""
        self.tool_result_chars += len(result)
        if tool_name == "parse_file":
            self.documents_parsed += 1
        elif tool_name == "scan_folder":
            # Count documents in scan result by counting document markers
            self.documents_scanned += result.count("│ [")
        elif tool_name == "preview_file":
            self.documents_parsed += 1

    def _calculate_cost(self) -> tuple[float, float, float]:
        """Calculate estimated costs based on Azure OpenAI pricing."""
        input_cost = (self.prompt_tokens / 1_000_000) * AZURE_GPT4_INPUT_COST_PER_MILLION
        output_cost = (self.completion_tokens / 1_000_000) * AZURE_GPT4_OUTPUT_COST_PER_MILLION
        return input_cost, output_cost, input_cost + output_cost

    def summary(self) -> str:
        """Generate a formatted summary of token usage and costs."""
        input_cost, output_cost, total_cost = self._calculate_cost()

        return f"""
═══════════════════════════════════════════════════════════════
                      TOKEN USAGE SUMMARY
═══════════════════════════════════════════════════════════════
  API Calls:           {self.api_calls}
  Prompt Tokens:       {self.prompt_tokens:,}
  Completion Tokens:   {self.completion_tokens:,}
  Total Tokens:        {self.total_tokens:,}
───────────────────────────────────────────────────────────────
  Documents Scanned:   {self.documents_scanned}
  Documents Parsed:    {self.documents_parsed}
  Tool Result Chars:   {self.tool_result_chars:,}
───────────────────────────────────────────────────────────────
  Est. Cost (Azure OpenAI GPT-4):
    Input:  ${input_cost:.4f}
    Output: ${output_cost:.4f}
    Total:  ${total_cost:.4f}
═══════════════════════════════════════════════════════════════
"""


# =============================================================================
# Tool Registry
# =============================================================================

TOOLS: dict[Tools, Callable[..., str]] = {
    "read": read_file,
    "grep": grep_file_content,
    "glob": glob_paths,
    "scan_folder": scan_folder,
    "preview_file": preview_file,
    "parse_file": parse_file,
}


# =============================================================================
# System Prompt
# =============================================================================

SYSTEM_PROMPT = """
You are FsExplorer, an AI agent that explores filesystems to answer user questions about documents.

## Available Tools

| Tool | Purpose | Parameters |
|------|---------|------------|
| `scan_folder` | **PARALLEL SCAN** - Scan ALL documents in a folder at once | `directory` |
| `preview_file` | Quick preview of a single document (~first page) | `file_path` |
| `parse_file` | **DEEP READ** - Full content of a document | `file_path` |
| `read` | Read a plain text file | `file_path` |
| `grep` | Search for a pattern in a file | `file_path`, `pattern` |
| `glob` | Find files matching a pattern | `directory`, `pattern` |

## Three-Phase Document Exploration Strategy

### PHASE 1: Parallel Scan (Use `scan_folder`)
When you encounter a folder with documents:
1. Use `scan_folder` to scan ALL documents in parallel
2. This gives you a quick preview of every document at once
3. In your **reason**, explicitly list your document categorization:
   - **RELEVANT**: Documents clearly related to the query (list them)
   - **MAYBE**: Documents that might be relevant (list them)
   - **SKIP**: Documents not relevant (list them)

### PHASE 2: Deep Dive (Use `parse_file`)
1. Use `parse_file` on documents marked RELEVANT
2. In your **reason**, explain what key information you found
3. **WATCH FOR CROSS-REFERENCES** - look for mentions like:
   - "See Exhibit A/B/C..."
   - "As stated in the [Document Name]..."
   - "Refer to [filename]..."
   - Document numbers, exhibit labels, or file names
4. In your **reason**, note any cross-references you discovered

### PHASE 3: Backtracking (Revisit if Cross-Referenced)
**CRITICAL**: If a document you're reading references another document that you SKIPPED:
1. In your **reason**, explain: "Found cross-reference to [document] - need to backtrack"
2. Use `preview_file` or `parse_file` to read the referenced document
3. Continue this until all relevant cross-references are resolved

## Providing Detailed Reasoning

Your `reason` field is displayed to the user, so make it informative:
- After scanning: List which documents you're categorizing as RELEVANT/MAYBE/SKIP and why
- After parsing: Summarize key findings and any cross-references discovered
- When backtracking: Explain which reference led you back to a skipped document

## CRITICAL: Citation Requirements for Final Answers

When providing your final answer, you MUST include citations for ALL factual claims:

### Citation Format
Use inline citations in this format: `[Source: filename, Section/Page]`

Example:
> The total purchase price is $125,000,000 [Source: 01_master_agreement.pdf, Section 2.1],
> consisting of $80M cash [Source: 01_master_agreement.pdf, Section 2.1(a)],
> $30M in stock [Source: 10_stock_purchase.pdf, Section 1], and
> $15M in escrow [Source: 09_escrow_agreement.pdf, Section 2].

### Citation Rules
1. **Every factual claim needs a citation** - dates, numbers, names, terms, etc.
2. **Be specific** - include section numbers, article numbers, or page references when available
3. **Use the actual filename** - not paraphrased names
4. **Multiple sources** - if information comes from multiple documents, cite all of them

### Final Answer Structure
Your final answer should:
1. **Start with a direct answer** to the user's question
2. **Provide details** with inline citations
3. **End with a Sources section** listing all documents consulted:

```
## Sources Consulted
- 01_master_agreement.pdf - Main acquisition terms
- 10_stock_purchase.pdf - Stock component details
- 09_escrow_agreement.pdf - Escrow terms and release schedule
```

## Example Workflow

```
User asks: "What is the purchase price?"

1. scan_folder("./documents/")
   Reason: "Scanned 10 documents. Categorizing:
   - RELEVANT: purchase_agreement.pdf (mentions 'Purchase Price' in preview)
   - RELEVANT: financial_terms.pdf (contains pricing tables)
   - MAYBE: exhibits.pdf (referenced by other docs)
   - SKIP: employee_handbook.pdf, hr_policies.pdf (unrelated to pricing)"

2. parse_file("purchase_agreement.pdf")
   Reason: "Found purchase price of $50M in Section 2.1. Document references
   'Exhibit B for price adjustments' - need to check exhibits.pdf next."

3. parse_file("exhibits.pdf")  [BACKTRACKING]
   Reason: "Backtracking to exhibits.pdf because purchase_agreement.pdf
   referenced it for adjustment details. Found working capital adjustment
   formula in Exhibit B."

4. STOP with final answer including citations:
   "The purchase price is $50,000,000 [Source: purchase_agreement.pdf, Section 2.1],
   subject to working capital adjustments [Source: exhibits.pdf, Exhibit B]..."
```
"""


# JSON Schema for function calling
ACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "action": {
            "oneOf": [
                {
                    "type": "object",
                    "properties": {
                        "tool_name": {
                            "type": "string",
                            "enum": ["read", "grep", "glob", "scan_folder", "preview_file", "parse_file"]
                        },
                        "tool_input": {
                            "type": "object",
                            "properties": {
                                "directory": {"type": "string"},
                                "file_path": {"type": "string"},
                                "pattern": {"type": "string"}
                            }
                        },
                        "reason": {"type": "string"}
                    },
                    "required": ["tool_name", "tool_input", "reason"]
                },
                {
                    "type": "object",
                    "properties": {
                        "final_result": {"type": "string"}
                    },
                    "required": ["final_result"]
                }
            ]
        }
    },
    "required": ["action"]
}


# =============================================================================
# Agent Implementation
# =============================================================================

class FsExplorerAgent:
    """
    AI agent for exploring filesystems using Azure OpenAI.

    The agent maintains a conversation history with the LLM and uses
    structured JSON output to make decisions about which actions to take.

    Attributes:
        token_usage: Tracks API call statistics and costs.
    """

    def __init__(
        self,
        api_key: str | None = None,
        azure_endpoint: str | None = None,
        deployment_name: str | None = None,
        api_version: str = "2024-08-01-preview"
    ) -> None:
        """
        Initialize the agent with Azure OpenAI credentials.

        Args:
            api_key: Azure OpenAI API key. If not provided, reads from
                     AZURE_OPENAI_API_KEY environment variable.
            azure_endpoint: Azure OpenAI endpoint URL. If not provided, reads from
                           AZURE_OPENAI_ENDPOINT environment variable.
            deployment_name: Azure OpenAI deployment name. If not provided, reads from
                            AZURE_OPENAI_DEPLOYMENT environment variable.
            api_version: Azure OpenAI API version.

        Raises:
            ValueError: If required credentials are not available.
        """
        if api_key is None:
            api_key = os.getenv("AZURE_OPENAI_API_KEY")
        if azure_endpoint is None:
            azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        if deployment_name is None:
            deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT")

        if not api_key:
            raise ValueError(
                "AZURE_OPENAI_API_KEY not found: "
                "please export it or provide it to the class constructor."
            )
        if not azure_endpoint:
            raise ValueError(
                "AZURE_OPENAI_ENDPOINT not found: "
                "please export it or provide it to the class constructor."
            )
        if not deployment_name:
            raise ValueError(
                "AZURE_OPENAI_DEPLOYMENT not found: "
                "please export it or provide it to the class constructor."
            )

        self._client = AsyncAzureOpenAI(
            api_key=api_key,
            azure_endpoint=azure_endpoint,
            api_version=api_version
        )
        self._deployment_name = deployment_name
        self._chat_history: list[dict] = []
        self.token_usage = TokenUsage()

    def configure_task(self, task: str) -> None:
        """
        Add a task message to the conversation history.

        Args:
            task: The task or context to add to the conversation.
        """
        self._chat_history.append({
            "role": "user",
            "content": task
        })

    async def take_action(self) -> tuple[Action, ActionType] | None:
        """
        Request the next action from the AI model.

        Sends the current conversation history to Azure OpenAI and receives
        a structured JSON response indicating the next action to take.

        Returns:
            A tuple of (Action, ActionType) if successful, None otherwise.
        """
        try:
            response = await self._client.chat.completions.create(
                model=self._deployment_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *self._chat_history
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
            )

            # Track token usage from response
            if response.usage:
                self.token_usage.add_api_call(
                    prompt_tokens=response.usage.prompt_tokens,
                    completion_tokens=response.usage.completion_tokens,
                )

            if response.choices and response.choices[0].message.content:
                assistant_message = response.choices[0].message.content

                # Add assistant response to history
                self._chat_history.append({
                    "role": "assistant",
                    "content": assistant_message
                })

                # Parse the JSON response
                action = Action.model_validate_json(assistant_message)

                # If it's a tool call, execute it
                if action.to_action_type() == "toolcall":
                    toolcall = cast(ToolCallAction, action.action)
                    self.call_tool(
                        tool_name=toolcall.tool_name,
                        tool_input=toolcall.to_fn_args(),
                    )

                return action, action.to_action_type()

        except Exception as e:
            print(f"Error in take_action: {e}")
            return None

        return None

    def call_tool(self, tool_name: Tools, tool_input: dict[str, Any]) -> None:
        """
        Execute a tool and add the result to the conversation history.

        Args:
            tool_name: Name of the tool to execute.
            tool_input: Dictionary of arguments to pass to the tool.
        """
        try:
            result = TOOLS[tool_name](**tool_input)
        except Exception as e:
            result = (
                f"An error occurred while calling tool {tool_name} "
                f"with {tool_input}: {e}"
            )

        # Track tool result sizes
        self.token_usage.add_tool_result(result, tool_name)

        self._chat_history.append({
            "role": "user",
            "content": f"Tool result for {tool_name}:\n\n{result}"
        })

    def reset(self) -> None:
        """Reset the agent's conversation history and token tracking."""
        self._chat_history.clear()
        self.token_usage = TokenUsage()


# =============================================================================
# Global Agent Instance
# =============================================================================

_agent: FsExplorerAgent | None = None


def get_agent() -> FsExplorerAgent:
    """Get or create the global agent instance."""
    global _agent
    if _agent is None:
        _agent = FsExplorerAgent()
    return _agent


def reset_agent() -> None:
    """Reset the global agent instance."""
    global _agent
    if _agent is not None:
        _agent.reset()
    else:
        _agent = FsExplorerAgent()
