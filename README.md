# exact-search - AI-Powered Document Analytics

> **Created by Vedant** | Based on [run-llama/fs-explorer](https://github.com/run-llama/fs-explorer)

A complete SaaS platform featuring AI-powered document search with intelligent analysis. Built with Next.js, shadcn/ui, and FastAPI.

## 🚀 What's New - SaaS Edition

**Complete SaaS Transformation**:
- ✨ Modern landing page with UnicornStudio animated hero
- 🎨 Professional brand identity (exact-search)
- 💳 Pricing page with 3 tiers
- 🔐 Authentication flow (login/signup)
- 📝 Blog and About pages
- 📊 AI-powered document dashboard at `/app`
- 🎭 shadcn/ui components (Lyra style, Amber theme)
- 📱 Fully responsive design

**Features**:
- Infinite marquee testimonials with 20 customer reviews
- Glassmorphism navbar with smooth scroll effects
- Features section with 6 key capabilities
- Solutions section for document-heavy workflows
- Complete footer with links
- SEO-optimized structure
- Created by Vedant

## Why Agentic Search?

Traditional RAG (Retrieval-Augmented Generation) has limitations:
- **Chunks lose context** — Splitting documents destroys relationships between sections
- **Cross-references are invisible** — "See Exhibit B" means nothing to embeddings
- **Similarity ≠ Relevance** — Semantic matching misses logical connections

This system uses a **three-phase strategy**:
1. **Parallel Scan** — Preview all documents in a folder at once
2. **Deep Dive** — Full extraction on relevant documents only
3. **Backtrack** — Follow cross-references to previously skipped documents

## Features

- 🔍 **6 Tools**: `scan_folder`, `preview_file`, `parse_file`, `read`, `grep`, `glob`
- 📄 **Document Support**: PDF, DOCX, PPTX, XLSX, HTML, Markdown (via Docling)
- 🤖 **Powered by**: Google Gemini 3 Flash with structured JSON output
- 💰 **Cost Efficient**: ~$0.001 per query with token tracking
- 🌐 **Web UI**: Real-time WebSocket streaming interface
- 📊 **Citations**: Answers include source references

## Installation

```bash
# Clone the repository
git clone https://github.com/PromtEngineer/agentic-file-search.git
cd agentic-file-search

# Install with uv (recommended)
uv pip install .

# Or with pip
pip install .

# Optional: Install performance optimizations (recommended)
uv pip install --group optimizations
# This adds: pypdf (faster PDF detection), docx2txt (3-5x faster DOCX parsing), torch (GPU support)
```

## Configuration

Create a `.env` file in the project root:

```bash
GOOGLE_API_KEY=your_api_key_here
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

## Usage

### 🌐 SaaS Platform (New!)

The platform now includes a complete marketing website and dashboard:

```bash
# Start the full stack
# Terminal 1: Backend
uv run uvicorn fs_explorer.server:app --host 127.0.0.1 --port 8000

# Terminal 2: Frontend
cd frontend
npm install    # First time only
npm run dev    # http://localhost:3000
```

**Available Routes**:
- **Landing Page**: `http://localhost:3000` - Marketing homepage with UnicornStudio hero
- **Pricing**: `http://localhost:3000/pricing` - 3 pricing tiers (Starter, Pro, Enterprise)
- **Blog**: `http://localhost:3000/blog` - Blog posts and updates
- **About**: `http://localhost:3000/about` - About page with creator info (Vedant)
- **Login**: `http://localhost:3000/login` - Authentication (demo)
- **Signup**: `http://localhost:3000/signup` - Registration (demo)
- **Dashboard**: `http://localhost:3000/app` - AI document search interface

### CLI

```bash
# Basic query
uv run explore --task "What is the purchase price in data/test_acquisition/?"

# Multi-document query
uv run explore --task "Look in data/large_acquisition/. What are all the financial terms including adjustments and escrow?"
```

### Web UI (Dashboard)

**New Modern UI** with shadcn components, JetBrains Mono font, and amber theme:

```bash
# Terminal 1: Start the FastAPI backend
uv run uvicorn fs_explorer.server:app --host 127.0.0.1 --port 8000

# Terminal 2: Start the Next.js frontend
cd frontend
npm install  # First time only
npm run dev

# Open http://localhost:3000 in your browser
```

**Features:**
- 🎨 Modern design with shadcn/ui (Lyra style, Amber theme)
- ⚡ Real-time WebSocket streaming
- 📊 Live execution log with color-coded steps
- 💬 Response panel with inline citations
- 📈 Token usage and cost tracking dashboard
- 🔤 JetBrains Mono font throughout

### Legacy Web UI

The original single-file HTML UI is still available:

```bash
# Start the server
uv run uvicorn fs_explorer.server:app --host 127.0.0.1 --port 8000

# Open http://127.0.0.1:8000 in your browser
```

## Architecture

```
User Query
    ↓
┌─────────────────┐
│ Workflow Engine │ ←→ LlamaIndex Workflows (event-driven)
└────────┬────────┘
         ↓
┌─────────────────┐
│     Agent       │ ←→ Gemini 3 Flash (structured JSON)
└────────┬────────┘
         ↓
┌─────────────────────────────────────────┐
│ scan_folder │ preview │ parse │ read │ grep │ glob │
└─────────────────────────────────────────┘
                    ↓
              Document Parser (Docling - local)
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed diagrams.

## Performance Optimizations

The system includes several automatic optimizations for **5-15x faster** document processing:

### Automatic Optimizations (Always Active)

1. **Parallel Processing** — Increased from 4 to 8 workers for faster folder scanning
2. **LRU Cache** — Intelligently caches up to 100 documents (500MB) to avoid re-parsing
3. **Smart PDF Handling** — Auto-detects text-based PDFs and skips OCR (3-10x faster)
4. **Fast DOCX Parsing** — Uses `docx2txt` when available (3-5x faster than Docling)
5. **Chunked Processing** — Memory-efficient parsing for large documents (100+ pages)

### Optional Enhancements

Install optimization dependencies for maximum performance:

```bash
uv pip install --group optimizations
```

**Performance Gains:**

| Optimization | Speed Improvement | Accuracy Impact |
|--------------|------------------|-----------------|
| Parallel workers (4→8) | **1.5-2x faster** | None |
| Skip OCR on text PDFs | **3-10x faster** | None |
| Fast DOCX parsing | **3-5x faster** | None (text-only) |
| LRU caching | **Instant** (cached docs) | None |
| **Combined** | **5-15x faster** | None to minimal |

### Cache Statistics

Check cache performance:

```python
from fs_explorer.fs import get_cache_stats

stats = get_cache_stats()
# Returns: {"entries": 25, "size_mb": 45.2, "max_entries": 100, "max_size_mb": 500}
```

### GPU Acceleration

GPU acceleration for Docling is automatically detected if PyTorch with CUDA is installed:

```bash
# Install PyTorch with CUDA support (optional)
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

## Test Documents

The repo includes test document sets for evaluation:

- `data/test_acquisition/` — 10 interconnected legal documents
- `data/large_acquisition/` — 25 documents with extensive cross-references

Example queries:
```bash
# Simple (single doc)
uv run explore --task "Look in data/test_acquisition/. Who is the CTO?"

# Cross-reference required
uv run explore --task "Look in data/test_acquisition/. What is the adjusted purchase price?"

# Multi-document synthesis
uv run explore --task "Look in data/large_acquisition/. What happens to employees after the acquisition?"
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| LLM | Google Gemini 3 Flash |
| Document Parsing | Docling (local, open-source) |
| Orchestration | LlamaIndex Workflows |
| CLI | Typer + Rich |
| Web Server | FastAPI + WebSocket |
| Package Manager | uv |

## Project Structure

```
src/fs_explorer/
├── agent.py      # Gemini client, token tracking
├── workflow.py   # LlamaIndex workflow engine
├── fs.py         # File tools: scan, parse, grep
├── models.py     # Pydantic models for actions
├── main.py       # CLI entry point
├── server.py     # FastAPI + WebSocket server
└── ui.html       # Single-file web interface
```

## Development

```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run tests
uv run pytest

# Lint
uv run ruff check .
```

## License

MIT

## Acknowledgments

- Original concept from [run-llama/fs-explorer](https://github.com/run-llama/fs-explorer)
- Document parsing by [Docling](https://github.com/DS4SD/docling)
- Powered by [Google Gemini](https://deepmind.google/technologies/gemini/)
