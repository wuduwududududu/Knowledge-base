from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.schemas import AskRequest, AskResponse, DocumentItem, UploadResponse
from app.services.database import Database
from app.services.llm import OpenAIChatClient, build_embedding_client
from app.services.rag import RAGService
from app.services.vector_store import VectorStore


settings = get_settings()
settings.data_path.mkdir(parents=True, exist_ok=True)
settings.vector_path.mkdir(parents=True, exist_ok=True)

database = Database(settings.sqlite_path)
vector_store = VectorStore(settings.vector_path)
embedding_client = build_embedding_client(settings)
chat_client = OpenAIChatClient(settings)
rag_service = RAGService(settings, database, vector_store, embedding_client, chat_client)

app = FastAPI(title=settings.app_name)

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    documents = [DocumentItem(**item) for item in rag_service.list_documents()]
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "app_name": settings.app_name,
            "documents": documents,
        },
    )


@app.get("/documents", response_model=list[DocumentItem])
async def list_documents() -> list[DocumentItem]:
    return [DocumentItem(**item) for item in rag_service.list_documents()]


@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    try:
        file_bytes = await file.read()
        if not file_bytes:
            raise ValueError("上传文件为空")
        return rag_service.ingest_document(file.filename or "", file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"文档处理失败: {exc}") from exc


@app.post("/ask", response_model=AskResponse)
async def ask_question(payload: AskRequest) -> AskResponse:
    try:
        return rag_service.ask(payload.question)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"问答失败: {exc}") from exc
