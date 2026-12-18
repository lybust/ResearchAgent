from app.pdf_reader import read_pdf_structure
from app.preprocessor import extract_paper_title, extract_abstract

pdf_path = "data/2402.17695v2.pdf"

# 1. 结构化读取 PDF
lines = read_pdf_structure(pdf_path)

print("PDF 结构化读取成功！")
print(f"全文行数：{len(lines)}")

# 2. 识别论文总标题
paper_title = extract_paper_title(lines)

print("\n========== 论文总标题识别结果 ==========\n")
print(paper_title)

expected_title = (
    "Geometric Deep Learning for Computer-Aided "
    "Design: A Survey"
)

if paper_title == expected_title:
    print("\n[通过] 论文总标题识别正确！")
else:
    print("\n[失败] 论文总标题识别存在偏差！")

# 3. 提取论文摘要
abstract = extract_abstract(lines)

print("\n========== 论文摘要提取结果 ==========\n")
print(abstract)

# 4. 摘要统计
print("\n========== 摘要统计 ==========\n")
print(f"摘要字符数：{len(abstract)}")
print(f"摘要单词数：{len(abstract.split())}")

# 5. 检查摘要边界
print("\n========== 摘要边界检查 ==========\n")
print(f"摘要开头：{abstract[:150]}")
print(f"摘要结尾：{abstract[-150:]}")