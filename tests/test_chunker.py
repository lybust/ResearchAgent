from app.document_builder import build_documents
from app.chunker import chunk_documents
from app.embedding import model

pdf_path = "data/2402.17695v2.pdf"

# 1. 构建章节级文档
documents = build_documents(pdf_path)

# 2. 切块并绑定元数据
chunks = chunk_documents(documents, model.tokenizer)

# 3. 查看前3个文本块
print("\n========== 文本块详情 ==========\n")

for chunk in chunks[:3]:

    print("文本块 ID：", chunk["id"])

    for key, value in chunk["metadata"].items():
        print(f"{key}: {value}")

    print("正文开头：", chunk["content"][:150])
    print("-" * 80)

# 4. 验证元数据
document_map = {
    doc["id"]: doc["metadata"]
    for doc in documents
}

metadata_valid = all(
    all(
        chunk["metadata"].get(key) == value
        for key, value in document_map[
            chunk["metadata"]["document_id"]
        ].items()
    )
    for chunk in chunks
)

# 5. 统计结果
print("\n========== 测试统计 ==========\n")

print("原始文档数量：", len(documents))
print("文本块总数：", len(chunks))

print("文本块 ID 是否唯一：",
      len({chunk["id"] for chunk in chunks}) == len(chunks))

print("Metadata 继承是否正确：", metadata_valid)

print("是否存在空文本块：",
      any(not chunk["content"].strip() for chunk in chunks))