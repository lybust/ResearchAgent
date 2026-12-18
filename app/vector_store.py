import chromadb


# 1. 创建持久化数据库客户端
client = chromadb.PersistentClient(
    path="./chroma_db"
)


# 2. 创建新版论文集合
collection = client.get_or_create_collection(
    name="research_papers_v2"
)


# 3. 存储文本块、向量及元数据
def add_chunks(
    chunks: list[dict],
    embeddings: list[list[float]]
):

    if len(chunks) != len(embeddings):
        raise ValueError("文本块数量与向量数量不一致")

    if not chunks:
        return

    ids = [chunk["id"] for chunk in chunks]

    documents = [
        chunk["content"]
        for chunk in chunks
    ]

    metadatas = [
        chunk["metadata"]
        for chunk in chunks
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )


# 4. 获取数据库中的文本块数量
def get_collection_count():

    return collection.count()


# 5. 向量检索
def search_chunks(
    query_embedding: list[float],
    n_results: int = 3,
    where: dict | None = None
):

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where=where
    )

    return results
