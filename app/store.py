from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

model = SentenceTransformer("BAAI/bge-small-en-v1.5")
client = QdrantClient(path="qdrant_data")
COLLECTION = "contracts"

def index_chunks(chunks):
    vectors = model.encode([c["text"] for c in chunks], normalize_embeddings=True)
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        COLLECTION,
        vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE),
    )
    client.upsert(COLLECTION, points=[
        PointStruct(id=i, vector=v.tolist(), payload=c)
        for i, (v, c) in enumerate(zip(vectors, chunks))
    ])

def search(question, k=3):
    q = model.encode(question, normalize_embeddings=True)
    hits = client.query_points(COLLECTION, query=q.tolist(), limit=k).points
    return [(round(h.score, 3), h.payload) for h in hits]

if __name__ == "__main__":
    from app.ingest import read_pdf
    from app.chunker import chunk_pages
    index_chunks(chunk_pages(read_pdf("data/sample.pdf")))
    for score, c in search("how do I give an AI memory of users?"):
        print(score, "page", c["page"], c["text"][:150], "\n---")
    client.close()