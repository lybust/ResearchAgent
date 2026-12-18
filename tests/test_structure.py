from app.pdf_reader import read_pdf
from app.preprocessor import (
    analyze_document_structure,
    split_document_into_sections
)
from app.document_builder import build_documents

pdf_path = "data/AI-Driven_Generation_of_3D_CAD_Models_A_Survey.pdf"

# 1. 检查原始文本
paper_text = read_pdf(pdf_path)

print("\n========== 原始文本提取 ==========")
print("全文字符数：", len(paper_text))
print("全文行数：", len(paper_text.splitlines()))

# 2. 检查标题识别
headings = analyze_document_structure(paper_text)

print("\n========== 标题识别结果 ==========")

for heading in headings:
    print(
        f"第{heading['line']}行："
        f"级别{heading['level']} - {heading['title']}"
    )

print("标题总数：", len(headings))

# 3. 检查章节拆分
sections = split_document_into_sections(paper_text)

print("\n========== 章节拆分结果 ==========")

for section in sections:
    print("一级章节：", section["section"])
    print("二级小节：", section["subsection"])
    print("正文字符数：", len(section["content"]))
    print("-" * 50)

print("正文单元数量：", len(sections))

# 4. 检查最终文档
documents = build_documents(pdf_path)

print("\n========== 最终文档 ==========")

for document in documents:
    print("文档ID：", document["id"])
    print("内容类型：", document["metadata"]["content_type"])
    print("字符数：", len(document["content"]))

# 5. 查看原始文本前150行
print("\n========== 原始文本前150行 ==========")

for index, line in enumerate(
    paper_text.splitlines()[:150], start=1
):
    print(f"{index}: {line!r}")