import fitz  # PyMuPDF

def read_pdf(path: str) -> list[dict]:
    pages = []
    with fitz.open(path) as doc:
        for i, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            if text:
                pages.append({"page": i, "text": text})
    return pages

if __name__ == "__main__":
    pages = read_pdf("data/sample.pdf")
    print(f"{len(pages)} pages read")
    print(pages[0]["text"][:500])