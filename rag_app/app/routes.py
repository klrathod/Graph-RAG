from pathlib import Path
import tempfile

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from app.schemas import QueryRequest, QueryResponse, UploadResponse
from ingestion.chunker import chunk_documents
from ingestion.embedder import store_chunks
from ingestion.graph_builder import build_graph
from ingestion.loader import load_pdf
from services.rag_service import RAGService

router = APIRouter()

UI_FILE = Path(__file__).resolve().parent.parent / "ui" / "index.html"

_rag_instance = None


def get_rag_service() -> RAGService:
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGService()
    return _rag_instance


@router.post("/query", response_model=QueryResponse)
def query_rag(request: QueryRequest):
    result = get_rag_service().query(request.query)

    return QueryResponse(
        answer=result["answer"],
        sources=result["sources"]
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a valid PDF file")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(await file.read())
            temp_path = tmp.name

        docs = load_pdf(temp_path)
        chunks = chunk_documents(docs)
        stored_count = store_chunks(chunks)
        build_graph(chunks)

        return UploadResponse(
            filename=file.filename,
            pages=len(docs),
            chunks=stored_count,
            message="PDF indexed successfully",
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Upload failed: {exc}") from exc
    finally:
        if temp_path:
            try:
                Path(temp_path).unlink(missing_ok=True)
            except Exception:
                pass


@router.get("/", response_class=HTMLResponse)
def ui_home():
    if not UI_FILE.exists():
        raise HTTPException(status_code=404, detail="UI file not found")
    return UI_FILE.read_text(encoding="utf-8")