# Developer Explorer (Azure OpenAI)

An AI-powered document search system that automatically reads and searches through your local `docs/` folder using **Azure OpenAI**. Simplified version without SaaS features - perfect for developers who want to explore their documentation locally.

## Features

- **Auto-configured**: Automatically scans `docs/` folder - no manual file uploads
- **Intelligent Search**: Query classification and decomposition for better results
- **Real-time Streaming**: Watch the AI agent work step-by-step
- **Multi-format Support**: PDF, DOCX, PPTX, XLSX, HTML, Markdown
- **Advanced Caching**: Multi-tier caching system for fast repeated queries
- **Parallel Processing**: Scans multiple documents simultaneously
- **Source Citations**: Every answer includes document sources

## Architecture

```
developer-explorer/
├── docs/                    # Place your documents here
│   ├── contracts/
│   ├── reports/
│   └── specifications/
├── frontend/                # Next.js UI (port 3001)
├── src/                     # Python backend (port 8000)
└── .cache/                  # Cache database
```

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- Azure OpenAI resource with:
  - GPT-4 or GPT-4 Turbo deployment
  - text-embedding-ada-002 deployment (for semantic caching)

### 1. Backend Setup

```bash
cd developer-explorer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# Configure Azure OpenAI credentials (edit .env file)
# AZURE_OPENAI_API_KEY=your-api-key
# AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
# AZURE_OPENAI_DEPLOYMENT=your-gpt4-deployment
# AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-ada-002

# Run server
python -m src.fs_explorer.server
```

Server will start at `http://localhost:8000`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

UI will be available at `http://localhost:3001`

## Usage

### 1. Add Documents

Place your documents in the `docs/` folder with subfolders for organization:

```
docs/
├── contracts/
│   ├── service_agreement.pdf
│   └── nda.docx
├── reports/
│   ├── quarterly_report.pdf
│   └── analysis.xlsx
└── specifications/
    └── requirements.md
```

### 2. Search

Open `http://localhost:3001` and enter your query:

**Example Queries:**
- "What documents are in the contracts folder?"
- "What is the total contract value?"
- "Who are the signing parties in the agreements?"
- "Summarize the Q4 financial report"
- "What are the key requirements in specifications?"

### 3. Watch the Agent Work

The UI shows:
- **Classification**: Is this a search or conversational query?
- **Decomposition**: How the query is broken into sub-questions
- **Execution Log**: Real-time tool calls (scan, preview, parse)
- **Response**: Answer with source citations
- **Stats**: Steps, documents scanned, tokens used, estimated cost

## Supported Document Formats

- **PDF** (.pdf) - with OCR for scanned documents
- **Word** (.docx, .doc)
- **PowerPoint** (.pptx)
- **Excel** (.xlsx)
- **HTML** (.html)
- **Markdown** (.md)

## How It Works

### Query Processing

1. **Classification**: Determines if query is conversational or requires search
2. **Decomposition**: Breaks complex queries into focused sub-queries
3. **Cache Check**: Looks for cached results (L1 memory, L2 disk, L3 semantic)
4. **Agent Execution**:
   - Scans folder for relevant documents (parallel)
   - Previews documents for relevance
   - Parses relevant documents in detail
   - Synthesizes answer with citations

### Caching System

- **L1 (Memory)**: Exact query matches, instant retrieval
- **L2 (Disk)**: Persistent cache with TTL
- **L3 (Semantic)**: Similar queries using embeddings

Cache dramatically speeds up repeated queries and saves API costs.

## Configuration

### Cache Settings

Edit `.cache/cache_config.json`:

```json
{
  "enabled": true,
  "l1_max_size": 100,
  "l2_max_size_mb": 500,
  "l2_ttl_hours": 24,
  "l3_enabled": true,
  "l3_similarity_threshold": 0.85
}
```

### Environment Variables

Required Azure OpenAI configuration (set in `.env` file):
- `AZURE_OPENAI_API_KEY`: Your Azure OpenAI API key
- `AZURE_OPENAI_ENDPOINT`: Your Azure OpenAI resource endpoint (e.g., `https://your-resource.openai.azure.com/`)
- `AZURE_OPENAI_DEPLOYMENT`: Your GPT-4/GPT-4 Turbo deployment name
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`: Your embedding deployment name (default: `text-embedding-ada-002`)

Optional:
- `CACHE_DB_PATH`: Custom cache location (default: `.cache/cache.db`)

## API Endpoints

### WebSocket
- `ws://localhost:8000/ws/explore` - Main search endpoint

### REST
- `GET /api/cache/stats` - Cache statistics
- `DELETE /api/cache/clear` - Clear cache
- `GET /api/sessions/{id}` - Session info
- `GET /api/sessions/{id}/history` - Query history

## Development

### Run Tests

```bash
# Backend tests
pytest

# Frontend tests
cd frontend && npm test
```

### CLI Mode

For quick testing without UI:

```bash
python -m src.fs_explorer.main --task "What is in the contracts folder?"
```

## Performance Tips

1. **Organize Documents**: Use subfolders - helps the agent navigate efficiently
2. **Specific Queries**: More specific queries = faster, better results
3. **Let Cache Work**: Repeated queries are instant (use cache stats to monitor)
4. **Large Documents**: The agent previews first, then parses only relevant docs

## Troubleshooting

### Backend Issues

**"Module not found" errors:**
```bash
pip install -e .  # Reinstall in editable mode
```

**"Azure OpenAI credentials not set":**
- Edit `.env` file and add your Azure OpenAI credentials
- Ensure all required variables are set: `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT`

**"Docs folder not found":**
- Ensure `docs/` exists in `developer-explorer/` root
- Server creates it automatically on startup

### Frontend Issues

**"Connection failed":**
- Ensure backend is running on port 8000
- Check WebSocket connection (browser console)

**"Module not found":**
```bash
cd frontend && npm install
```

## Architecture Details

### Backend (Python)
- **FastAPI**: WebSocket + REST API
- **LangGraph**: Agentic workflow orchestration
- **Docling**: Document parsing (PDF, DOCX, etc.)
- **Azure OpenAI GPT-4**: LLM for reasoning and document analysis
- **Azure OpenAI Embeddings**: Semantic similarity matching
- **SQLite**: Persistent cache storage

### Frontend (Next.js)
- **React 19**: UI framework
- **Tailwind CSS**: Styling
- **WebSocket**: Real-time streaming
- **shadcn/ui**: UI components

## Credits

- Built with [Docling](https://github.com/DS4SD/docling) for document parsing
- Powered by [Azure OpenAI](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
- UI inspired by technical aesthetics

## License

MIT License - feel free to modify and use for your projects.
