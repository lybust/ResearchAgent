from sentence_transformers import SentenceTransformer
model = SentenceTransformer("BAAI/bge-small-en-v1.5")
def get_embeddings(texts: list[str]) -> list[list[float]]:
    vectors = model.encode(texts)
    return vectors.tolist()

def get_embedding(text: str) -> list[float]:
    vector = model.encode(text)
    return vector.tolist()