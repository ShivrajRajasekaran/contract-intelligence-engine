def chunk_pages(pages, max_chars=1000, overlap=150):
    chunks = []
    for p in pages:
        text = p["text"]
        start = 0
        while start < len(text):
            end = min(start + max_chars, len(text))
            if end < len(text):
                cut = text.rfind("\n", start, end)
                if cut > start + max_chars // 2:
                    end = cut
            chunks.append({
                "id": f"p{p['page']}_{len(chunks)}",
                "page": p["page"],
                "text": text[start:end].strip(),
            })
            if end == len(text):
                break
            start = end - overlap
            start = text.find(" ", start) + 1 or start
    return chunks

if __name__ == "__main__":
    from app.ingest import read_pdf
    chunks = chunk_pages(read_pdf("data/sample.pdf"))
    print(f"{len(chunks)} chunks")
    for c in chunks[:3]:
        print(c["id"], c["page"], c["text"][:120], "\n---")