from app.embedding import get_embedding
from app.vector_store import search_chunks


def retrieve(
    query: str,
    top_k: int = 5,
    paper_id: str | None = None,
    content_type: str | None = None
) -> list[dict]:

    # 1. 构建 Metadata 筛选条件
    conditions = []

    if paper_id:
        conditions.append({"paper_id": paper_id})

    if content_type:
        conditions.append({"content_type": content_type})

    if len(conditions) == 0:
        where = None

    elif len(conditions) == 1:
        where = conditions[0]

    else:
        where = {"$and": conditions}

    # 2. 将用户问题转换为向量
    query_embedding = get_embedding(query)

    # 3. 执行向量检索
    results = search_chunks(
        query_embedding=query_embedding,
        n_results=top_k,
        where=where
    )

    # 4. 整理检索结果
    retrieved_documents = []

    for index, document_id in enumerate(results["ids"][0]):

        retrieved_documents.append({
            "id": document_id,
            "content": results["documents"][0][index],
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return retrieved_documents