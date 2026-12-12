import os
import re
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ValidationError
from app.store import search, client

load_dotenv()
llm = OpenAI(base_url=os.getenv("LLM_BASE_URL"), api_key=os.getenv("LLM_API_KEY"))


class Citation(BaseModel):
    page: int
    quote: str


class Answer(BaseModel):
    answer: str
    citations: list[Citation]


class AnswerOut(Answer):
    verified: bool


PROMPT = """Answer using only the context below.
Reply in JSON: {{"answer": "...", "citations": [{{"page": 3, "quote": "words copied exactly from the context"}}]}}
Copy every quote word for word from the context.
If the context does not answer it, reply {{"answer": "Not found in the document.", "citations": []}}

Context:
{context}

Question: {question}"""


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def answer(question):
    hits = search(question, k=4)
    context = "\n\n".join(f"[p{c['page']}] {c['text']}" for _, c in hits)

    result = None
    for attempt in range(2):
        resp = llm.chat.completions.create(
            model=os.getenv("LLM_MODEL"),
            temperature=0,
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": PROMPT.format(context=context, question=question)}],
        )
        raw = resp.choices[0].message.content
        try:
            result = Answer.model_validate_json(raw)
            break
        except ValidationError as e:
            print(f"Invalid reply (try {attempt + 1}):", e.errors()[0]["msg"], "|", raw[:300])

    if result is None:
        return {"answer": "The model gave an invalid reply. Please try again.",
                "citations": [], "verified": False}

    verified = all(
        any(norm(cit.quote) in norm(c["text"]) for _, c in hits if c["page"] == cit.page)
        for cit in result.citations
    )
    return {**result.model_dump(), "verified": verified}


if __name__ == "__main__":
    print(answer("What is the termination notice period?"))
    client.close()