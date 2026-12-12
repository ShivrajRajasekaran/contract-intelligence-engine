import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from app.ingest import read_pdf
from app.chunker import chunk_pages
from app.store import index_chunks
from app.answer import answer, AnswerOut

app = FastAPI(title="Contract Intelligence Engine")


class Question(BaseModel):
    question: str


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    path = f"data/{file.filename}"
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    pages = read_pdf(path)
    if not pages:
        raise HTTPException(422, "No text found. The PDF may be a scan.")
    chunks = chunk_pages(pages)
    index_chunks(chunks)
    return {"file": file.filename, "pages": len(pages), "chunks": len(chunks)}


@app.post("/ask", response_model=AnswerOut)
def ask(q: Question):
    if not q.question.strip():
        raise HTTPException(400, "Question cannot be empty")
    return answer(q.question)