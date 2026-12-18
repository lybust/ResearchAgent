from app.document_builder import build_documents
from app.chunker import chunk_documents
from app.embedding import model, get_embeddings
from app.vector_store import (
    add_chunks,
    get_collection_count,
    collection
)

pdf_path = "data/2402.17695v2.pdf"

# 1. 构建章节级文档
documents = build_documents(pdf_path)
print("章节级文档数量：", len(documents))

# 2. 切块并绑定 Metadata
chunks = chunk_documents(documents, model.tokenizer)
print("文本块数量：", len(chunks))

# 3. 批量向量化
texts = [chunk["content"] for chunk in chunks]
embeddings = get_embeddings(texts)
print("向量数量：", len(embeddings))

# 4. 写入 ChromaDB
print("写入前数据库数量：", get_collection_count())

add_chunks(chunks, embeddings)

print("写入后数据库数量：", get_collection_count())

# 5. 读取第一条记录
result = collection.get(
    ids=[chunks[0]["id"]],
    include=["documents", "metadatas", "embeddings"]
)

print("\n========== 数据库存储验证 ==========\n")

print("文本块 ID：", result["ids"][0])
print("向量维度：", len(result["embeddings"][0]))

print("\nMetadata：")

for key, value in result["metadatas"][0].items():
    print(f"{key}: {value}")

print("\n正文开头：")
print(result["documents"][0][:200])

print("\n========== 一致性检查 ==========\n")

print("正文是否一致：",
      result["documents"][0] == chunks[0]["content"])

print("Metadata 是否一致：",
      result["metadatas"][0] == chunks[0]["metadata"])