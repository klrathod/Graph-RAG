# Graph RAG Application (FastAPI + Qdrant + Neo4j + Ollama/OpenAI)

This project is a practical Graph RAG pipeline that supports:

- PDF upload and page-aware chunking
- Vector indexing in Qdrant
- Entity graph indexing in Neo4j
- Hybrid retrieval (vector + graph)
- Answer generation using Ollama or OpenAI
- Browser UI for upload + query

## Project Structure

```text
AI_FLOW/
├── setup.sh                  # One-command setup + run script
└── rag_app/
		├── app/                  # FastAPI app and routes
		├── config/               # Environment config
		├── db/                   # Qdrant + Neo4j adapters
		├── ingestion/            # Loader/chunker/embed/graph builder
		├── llm/                  # LLM + embedding providers
		├── retrieval/            # Vector/graph/hybrid retrieval
		├── services/             # RAG service orchestration
		├── ui/                   # Frontend (upload + query page)
		├── tests/                # Test suite
		├── requirements.txt
		└── .env
```

## Prerequisites

Install these first:

1. Python 3.12+
2. Docker Desktop (running)
3. Ollama
   - macOS: `brew install ollama`

## Quick Start (Recommended)

From project root:

```bash
chmod +x setup.sh
./setup.sh
```

What `setup.sh` does:

1. Creates `.venv` if missing
2. Activates the virtual environment
3. Installs Python dependencies from `rag_app/requirements.txt`
4. Starts Ollama (if not running)
5. Pulls required Ollama models
6. Starts FastAPI server on port `8000`

Open:

- UI: `http://127.0.0.1:8000`

## Start Data Services (Qdrant and Neo4j)

Run once (or whenever containers are stopped):

```bash
docker run -d --name qdrant -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant
docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password -v neo4j_data:/data neo4j:latest
```

If containers already exist:

```bash
docker start qdrant neo4j
```

Optional (recommended): keep them auto-starting after reboot:

```bash
docker update --restart unless-stopped qdrant neo4j
```

## Manual Setup (Without setup.sh)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r rag_app/requirements.txt

# Start Ollama server (new terminal)
ollama serve

# Pull required models
ollama pull llama3.1:8b
ollama pull nomic-embed-text

# Start API
cd rag_app
python -m uvicorn app.main:app --reload --app-dir "$(pwd)" --port 8000
```

## Environment Variables

Configured in `rag_app/.env` and read by `rag_app/config/settings.py`.

Key variables:

- `LLM_PROVIDER` = `ollama` or `openai`
- `OLLAMA_MODEL` (default: `llama3.1:8b`)
- `OLLAMA_BASE_URL` (default: `http://localhost:11434`)
- `OPENAI_API_KEY` (required if `LLM_PROVIDER=openai`)
- `QDRANT_URL` (default: `http://localhost:6333`)
- `QDRANT_COLLECTION` (default: `rag`)
- `NEO4J_URI` (default: `bolt://localhost:7687`)
- `NEO4J_USERNAME` (default: `neo4j`)
- `NEO4J_PASSWORD` (default: `password`)

Example `.env`:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1:8b
OLLAMA_BASE_URL=http://localhost:11434

QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION=rag

NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
```

## How to Use

1. Open `http://127.0.0.1:8000`
2. Upload a PDF
3. Wait for `PDF indexed successfully`
4. Enter a question and click Ask

## API Endpoints

- `GET /` - Web UI
- `POST /upload` - Upload and index PDF
  - form-data key: `file`
- `POST /query` - Query indexed knowledge
  - body:

```json
{
  "query": "What is this document about?"
}
```

## Run Tests

From `rag_app` directory:

```bash
python -m pytest -q tests
```

## Troubleshooting

### 1) `503` on upload (`Could not store vectors in Qdrant`)

- Ensure Qdrant is running:
  - `docker ps | grep qdrant`
- Ensure `QDRANT_URL` matches running container port

### 2) `500` on upload (`Couldn't connect to localhost:7687`)

- Ensure Neo4j is running:
  - `docker ps | grep neo4j`
- Ensure credentials in `.env` match `NEO4J_AUTH`

### 3) Ollama connection errors

- Start server: `ollama serve`
- Confirm model exists: `ollama list`
- Pull missing models:
  - `ollama pull llama3.1:8b`
  - `ollama pull nomic-embed-text`

### 4) Port already in use (`8000`)

- Start on another port:

```bash
PORT=8001 ./setup.sh
```

## Notes

- First upload may take longer because embeddings and vector collection initialization run on first use.
- The app auto-creates the Qdrant collection if it does not exist.
