from app.document_builder import build_documents

pdf_path = "data/2402.17695v2.pdf"

documents = build_documents(pdf_path)

print("\n========== 标准化文档测试 ==========\n")

for document in documents:

    print("文档 ID：", document["id"])

    for key, value in document["metadata"].items():
        print(f"{key}: {value}")

    print("正文字符数：", len(document["content"]))
    print("正文开头：", document["content"][:100])

    print("-" * 80)


print("\n========== 文档统计 ==========\n")

print("文档总数：", len(documents))

print("摘要数量：", sum(
    doc["metadata"]["content_type"] == "abstract"
    for doc in documents
))

print("正文单元数量：", sum(
    doc["metadata"]["content_type"] == "body"
    for doc in documents
))

print("文档 ID 是否唯一：",
      len({doc["id"] for doc in documents}) == len(documents))

print("最长文档字符数：",
      max(len(doc["content"]) for doc in documents))