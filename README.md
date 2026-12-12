# Contract Intelligence Engine

Ask questions about a contract and get answers that quote the exact clause and page, with every quote checked against the document.

## Results
| Metric | Score |
|---|---|
| Answer accuracy | 6/6 |
| Verified citations | 6/6 |
| Average latency | 1.2s |

## How it works
1. **Ingest:** PyMuPDF reads the PDF page by page
2. **Chunk:** about 1,000 characters with overlap, each chunk keeps its page
3. **Embed and store:** bge-small embeddings in Qdrant
4. **Retrieve:** top 4 chunks by cosine similarity
5. **Answer:** gpt-oss-120b on Groq, JSON output checked by Pydantic, one retry
6. **Verify:** each quote is matched against the retrieved text
7. **Refuse:** "Not found in the document." when the context doesn't answer

## Tech stack
Python, FastAPI, Pydantic, Qdrant, sentence-transformers, PyMuPDF, Groq

## Run it
```
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```
Open localhost:8000/docs, upload a PDF with /upload, ask with /ask.

## Evaluate
```
python -m eval.run_eval
```

## Next
Real contracts from CUAD, reranking, hybrid search, Docker, and a Streamlit UI.