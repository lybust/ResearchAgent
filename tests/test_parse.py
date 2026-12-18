from app.document_builder import build_documents

pdf_path = input("请输入 PDF 文件完整路径：").strip().strip('"')

documents = build_documents(pdf_path)

print("\n文档单元数量：", len(documents))

for doc in documents:
    metadata = doc["metadata"]

    print("-" * 50)
    print("章节：", metadata["section"])
    print("内容类型：", metadata["content_type"])
    print("字符数量：", len(doc["content"]))
    print("正文预览：", doc["content"][:200])