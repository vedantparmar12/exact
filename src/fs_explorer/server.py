"""
FastAPI server for FsExplorer web UI.

Provides a WebSocket endpoint for real-time workflow streaming
and serves the single-page HTML interface.
"""

import json
import asyncio
import os
import re
import time
import logging
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .workflow import (
    workflow,
    InputEvent,
    ToolCallEvent,
    GoDeeperEvent,
    AskHumanEvent,
    HumanAnswerEvent,
    ExplorationEndEvent,
    get_agent,
    reset_agent,
)
from .classifier import QueryClassifier
from .decomposer import QueryDecomposer
from .query_models import ConversationalResponse
from .cache import MultiTierCache
from .cache_config import load_cache_config
from .session import SessionManager, Session, QueryRecord

logger = logging.getLogger(__name__)

app = FastAPI(title="FsExplorer", description="AI-powered filesystem exploration")

# Global cache and session manager instances
cache_system: Optional[MultiTierCache] = None
session_manager: Optional[SessionManager] = None


@app.on_event("startup")
async def startup_event():
    """Initialize cache and session systems on server startup."""
    global cache_system, session_manager

    try:
        # Load configuration
        config = load_cache_config()

        # Initialize cache system
        if config.enabled:
            cache_db_path = Path(config.cache_db_path)
            cache_db_path.parent.mkdir(parents=True, exist_ok=True)

            cache_system = MultiTierCache(config, str(cache_db_path))
            await cache_system.initialize()
            logger.info(f"Cache system initialized (db_path={cache_db_path})")

            # Initialize session manager
            session_manager = SessionManager(str(cache_db_path))
            await session_manager.initialize()
            logger.info("Session manager initialized")

            # Start background cleanup task
            asyncio.create_task(background_cleanup_task())
        else:
            logger.info("Cache system disabled by configuration")

    except Exception as e:
        logger.error(f"Failed to initialize cache/session systems: {e}")
        logger.warning("Continuing without cache")


async def background_cleanup_task():
    """Periodically cleanup expired cache entries and old sessions."""
    while True:
        try:
            await asyncio.sleep(3600)  # Every hour

            if cache_system:
                # Cleanup expired L2 entries
                expired_count = await cache_system.l2_cache.cleanup_expired()
                logger.info(f"Cleaned up {expired_count} expired cache entries")

            if session_manager:
                # Cleanup sessions older than configured days
                old_sessions = await session_manager.cleanup_old_sessions(
                    days=cache_system.config.session_cleanup_days if cache_system else 30
                )
                logger.info(f"Cleaned up {old_sessions} old sessions")

        except Exception as e:
            logger.error(f"Background cleanup error: {e}")


class TaskRequest(BaseModel):
    """Request model for task submission."""
    task: str
    folder: str = "."


# =============================================================================
# Conversational Response Templates
# =============================================================================

CONVERSATIONAL_TEMPLATES = {
    "greeting": {
        "message": "Hello! I'm FsExplorer, an AI assistant that helps you search and analyze documents. What would you like to know?",
        "suggested_queries": [
            "What documents are in this folder?",
            "Find all PDF files",
            "What is the purchase price in the contracts?"
        ]
    },
    "capabilities": {
        "message": "I can help you explore documents! I can:\n\n"
                   "• Search through PDFs, Word docs, PowerPoints, and more\n"
                   "• Answer questions about document contents\n"
                   "• Find specific information across multiple files\n"
                   "• Provide citations for all my answers\n\n"
                   "Try asking me a question about your documents!",
        "suggested_queries": [
            "What is the total value of the acquisition?",
            "Who are the parties in the agreement?",
            "When is the closing date?"
        ]
    },
    "thanks": {
        "message": "You're welcome! Let me know if you need anything else.",
        "suggested_queries": []
    },
    "goodbye": {
        "message": "Goodbye! Feel free to come back anytime you need to search your documents.",
        "suggested_queries": []
    }
}


def generate_conversational_response(query: str) -> ConversationalResponse:
    """Generate appropriate response for conversational queries."""
    query_lower = query.lower().strip()

    if re.match(r"^(hi|hello|hey|greetings|yo|sup)", query_lower):
        return ConversationalResponse(**CONVERSATIONAL_TEMPLATES["greeting"])
    elif re.search(r"(what can you do|capabilities|help|how do i use)", query_lower):
        return ConversationalResponse(**CONVERSATIONAL_TEMPLATES["capabilities"])
    elif re.match(r"^(thanks|thank you|thx)", query_lower):
        return ConversationalResponse(**CONVERSATIONAL_TEMPLATES["thanks"])
    elif re.match(r"^(bye|goodbye|see ya)", query_lower):
        return ConversationalResponse(**CONVERSATIONAL_TEMPLATES["goodbye"])
    else:
        # Generic fallback
        return ConversationalResponse(
            message="I'm not sure I understand. Could you please ask me a specific question about your documents?",
            suggested_queries=CONVERSATIONAL_TEMPLATES["greeting"]["suggested_queries"]
        )


@app.get("/", response_class=HTMLResponse)
async def get_ui():
    """Serve the main UI HTML file."""
    html_path = Path(__file__).parent / "ui.html"
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text(), status_code=200)
    return HTMLResponse(content="<h1>UI not found</h1>", status_code=404)


@app.get("/api/folders")
async def list_folders(path: str = "."):
    """
    List folders in the given path.
    Returns list of folder names and current path info.
    """
    try:
        base_path = Path(path).resolve()
        if not base_path.exists():
            return JSONResponse({"error": "Path not found"}, status_code=404)
        if not base_path.is_dir():
            return JSONResponse({"error": "Not a directory"}, status_code=400)
        
        # Get folders (non-hidden)
        folders = sorted([
            f.name for f in base_path.iterdir()
            if f.is_dir() and not f.name.startswith('.')
        ])
        
        # Get parent path (if not at root)
        parent = str(base_path.parent) if base_path != base_path.parent else None
        
        return {
            "current": str(base_path),
            "parent": parent,
            "folders": folders,
            "files_count": len([f for f in base_path.iterdir() if f.is_file()]),
        }
    except PermissionError:
        return JSONResponse({"error": "Permission denied"}, status_code=403)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


# =============================================================================
# Cache Management Endpoints
# =============================================================================


@app.get("/api/cache/stats")
async def get_cache_stats():
    """Get cache statistics across all levels."""
    if not cache_system:
        return JSONResponse({"error": "Cache not initialized"}, status_code=503)

    try:
        stats = await cache_system.get_stats()
        return stats.to_dict()
    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)


@app.delete("/api/cache/clear")
async def clear_cache(folder: Optional[str] = None, query: Optional[str] = None):
    """
    Clear cache entries.

    Query parameters:
        folder: Only clear entries for this folder (optional)
        query: Only clear entries matching this query (optional)
    """
    if not cache_system:
        return JSONResponse({"error": "Cache not initialized"}, status_code=503)

    try:
        counts = await cache_system.invalidate(folder, query)
        return {
            "message": "Cache cleared successfully",
            "counts": counts,
            "total": sum(counts.values())
        }
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)


# =============================================================================
# Session Management Endpoints
# =============================================================================


@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session metadata."""
    if not session_manager:
        return JSONResponse({"error": "Session manager not initialized"}, status_code=503)

    try:
        session = await session_manager.get_session(session_id)
        if not session:
            return JSONResponse({"error": "Session not found"}, status_code=404)

        # Get session stats
        stats = await session_manager.get_session_stats(session_id)

        return {
            "session_id": session.session_id,
            "created_at": session.created_at,
            "last_accessed": session.last_accessed,
            "metadata": session.metadata,
            "stats": stats
        }
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/sessions/{session_id}/history")
async def get_session_history(session_id: str, limit: int = 50):
    """
    Get query history for a session.

    Query parameters:
        limit: Maximum number of records to return (default: 50, max: 200)
    """
    if not session_manager:
        return JSONResponse({"error": "Session manager not initialized"}, status_code=503)

    try:
        # Enforce max limit
        limit = min(limit, 200)

        history = await session_manager.get_history(session_id, limit)

        # Convert to JSON-serializable format
        history_data = [
            {
                "original_query": record.original_query,
                "decomposed_queries": record.decomposed_queries,
                "cache_hit": record.cache_hit,
                "cache_level": record.cache_level,
                "timestamp": record.timestamp,
                "tokens_used": record.tokens_used,
                "tokens_saved": record.tokens_saved,
                # Don't include full result to keep response size manageable
                "has_result": record.result is not None
            }
            for record in history
        ]

        return {
            "session_id": session_id,
            "history": history_data,
            "count": len(history_data)
        }
    except Exception as e:
        logger.error(f"Error getting session history: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)


@app.websocket("/ws/explore")
async def websocket_explore(websocket: WebSocket):
    """
    WebSocket endpoint for real-time exploration streaming.
    
    Protocol:
    1. Client sends: {"task": "user question"}
    2. Server streams events: {"type": "...", "data": {...}}
    3. Final event: {"type": "complete", "data": {...}}
    """
    await websocket.accept()
    
    try:
        # Receive the task
        data = await websocket.receive_json()
        task = data.get("task", "")
        folder = data.get("folder", ".")
        session_id = data.get("session_id")  # Optional session ID from client

        if not task:
            await websocket.send_json({
                "type": "error",
                "data": {"message": "No task provided"}
            })
            return

        # Create or retrieve session
        if session_manager:
            if not session_id:
                session_id = await session_manager.create_session({
                    "folder": folder,
                    "initial_query": task
                })
                await websocket.send_json({
                    "type": "session_created",
                    "data": {"session_id": session_id}
                })
            else:
                # Update existing session access time
                await session_manager.update_session_access(session_id)

        # === NEW: CLASSIFICATION STEP ===
        classifier = QueryClassifier()
        classification = await classifier.classify(task)

        # Send classification event
        await websocket.send_json({
            "type": "classification",
            "data": {
                "query_type": classification.query_type,
                "confidence": classification.confidence,
                "method": classification.method,
                "reasoning": classification.reasoning
            }
        })

        # === NEW: HANDLE CONVERSATIONAL QUERIES ===
        if classification.query_type == "conversational":
            response = generate_conversational_response(task)
            await websocket.send_json({
                "type": "conversational_response",
                "data": {
                    "message": response.message,
                    "suggested_queries": response.suggested_queries
                }
            })
            return

        # Validate folder
        folder_path = Path(folder).resolve()
        if not folder_path.exists() or not folder_path.is_dir():
            await websocket.send_json({
                "type": "error",
                "data": {"message": f"Invalid folder: {folder}"}
            })
            return

        # Change to target folder
        original_cwd = os.getcwd()
        os.chdir(folder_path)

        # Reset agent for fresh state
        reset_agent()

        # === NEW: DECOMPOSITION STEP ===
        decomposer = QueryDecomposer()
        decomposed = await decomposer.decompose(task)

        # Send decomposition event
        await websocket.send_json({
            "type": "decomposition",
            "data": {
                "original_query": decomposed.original_query,
                "sub_queries": decomposed.sub_queries,
                "reasoning": decomposed.reasoning
            }
        })

        # === NEW: CACHE CHECK ===
        primary_query = decomposed.sub_queries[0]
        cache_result = None

        if cache_system:
            cache_result = await cache_system.get(primary_query, str(folder_path))

            if cache_result:
                entry, cache_level = cache_result

                # Send cache hit event
                await websocket.send_json({
                    "type": "cache_hit",
                    "data": {
                        "cache_level": cache_level,
                        "tokens_saved": entry.tokens_saved,
                        "age_seconds": entry.age_seconds()
                    }
                })

                # Record in session history
                if session_manager and session_id:
                    await session_manager.record_query(session_id, QueryRecord(
                        original_query=task,
                        decomposed_queries=decomposed.sub_queries,
                        cache_hit=True,
                        cache_level=cache_level,
                        result=entry.result,
                        timestamp=time.time(),
                        tokens_used=0,
                        tokens_saved=entry.tokens_saved
                    ))

                # Send cached result directly
                await websocket.send_json({
                    "type": "complete",
                    "data": {
                        **entry.result,
                        "from_cache": True,
                        "cache_level": cache_level
                    }
                })
                return

            # Send cache miss event
            await websocket.send_json({
                "type": "cache_miss",
                "data": {"checking_l3": cache_system.config.l3_enabled}
            })

        # Send start event
        await websocket.send_json({
            "type": "start",
            "data": {"task": task, "folder": str(folder_path)}
        })

        # === MODIFIED: Run workflow with decomposed context ===
        context = f"""Original question: {task}

This question has been decomposed into sub-questions:
{chr(10).join(f'{i+1}. {sq}' for i, sq in enumerate(decomposed.sub_queries))}

Please focus on answering: {primary_query}

Keep the other sub-questions in mind as you explore."""

        # Run the workflow
        step_number = 0
        handler = workflow.run(start_event=InputEvent(task=context))
        
        async for event in handler.stream_events():
            if isinstance(event, ToolCallEvent):
                step_number += 1
                await websocket.send_json({
                    "type": "tool_call",
                    "data": {
                        "step": step_number,
                        "tool_name": event.tool_name,
                        "tool_input": event.tool_input,
                        "reason": event.reason,
                    }
                })
                
            elif isinstance(event, GoDeeperEvent):
                step_number += 1
                await websocket.send_json({
                    "type": "go_deeper",
                    "data": {
                        "step": step_number,
                        "directory": event.directory,
                        "reason": event.reason,
                    }
                })
                
            elif isinstance(event, AskHumanEvent):
                step_number += 1
                await websocket.send_json({
                    "type": "ask_human",
                    "data": {
                        "step": step_number,
                        "question": event.question,
                        "reason": event.reason,
                    }
                })
                
                # Wait for human response
                response_data = await websocket.receive_json()
                if response_data.get("type") == "human_response":
                    handler.ctx.send_event(
                        HumanAnswerEvent(response=response_data.get("response", ""))
                    )
        
        # Get final result
        result = await handler

        # Get token usage
        agent = get_agent()
        usage = agent.token_usage
        input_cost, output_cost, total_cost = usage._calculate_cost()

        # Prepare result data
        result_data = {
            "final_result": result.final_result,
            "error": result.error,
            "stats": {
                "steps": step_number,
                "api_calls": usage.api_calls,
                "documents_scanned": usage.documents_scanned,
                "documents_parsed": usage.documents_parsed,
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens,
                "tool_result_chars": usage.tool_result_chars,
                "estimated_cost": round(total_cost, 6),
            }
        }

        # === NEW: STORE IN CACHE ===
        if cache_system:
            await cache_system.put(
                query=primary_query,
                folder=str(folder_path),
                result=result_data,
                tokens_used=usage.total_tokens
            )

        # Record in session history
        if session_manager and session_id:
            await session_manager.record_query(session_id, QueryRecord(
                original_query=task,
                decomposed_queries=decomposed.sub_queries,
                cache_hit=False,
                cache_level=None,
                result=result_data,
                timestamp=time.time(),
                tokens_used=usage.total_tokens,
                tokens_saved=0
            ))

        await websocket.send_json({
            "type": "complete",
            "data": result_data
        })
        
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "data": {"message": str(e)}
        })
    finally:
        # Restore original working directory
        if 'original_cwd' in locals():
            os.chdir(original_cwd)


def run_server(host: str = "127.0.0.1", port: int = 8000):
    """Run the FastAPI server."""
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()

