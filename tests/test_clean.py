from app.pdf_reader import read_pdf
from app.preprocessor import clean_text

pdf_path = "data/2402.17695v2.pdf"
paper_text = read_pdf(pdf_path)

# 1. 典型案例测试
test_cases = [
    ("tech-\nnology", "technology"),
    ("gen-\nerative", "generative"),
    ("Eu-\nclidean", "Euclidean"),
    ("pro-\ncessing", "processing"),
    ("learning-\nbased", "learning-based"),
    ("computer-\naided", "computer-aided"),
    ("Sketch-\nGraphs", "SketchGraphs"),
    ("deep\nlearning", "deep learning"),
    ("Computer-Aided", "Computer-Aided"),
    ("[57], [58]", "[57], [58]")
]

print("\n========== 断词恢复测试 ==========\n")

passed = 0

for original, expected in test_cases:

    result = clean_text(original, paper_text)

    if result == expected:
        status = "通过"
        passed += 1
    else:
        status = "失败"

    print(f"[{status}]")
    print(f"原始文本：{original!r}")
    print(f"清洗结果：{result}")
    print(f"预期结果：{expected}")
    print("-" * 50)

print(f"测试通过：{passed}/{len(test_cases)}")


# 2. 真实论文断词测试
import re

matches = re.finditer(
    r"[A-Za-z]+-[ \t]*\r?\n[ \t]*[A-Za-z]+",
    paper_text
)

print("\n========== 真实论文断词恢复 ==========\n")

for index, match in enumerate(matches):

    if index >= 50:
        break

    original = match.group()
    result = clean_text(original, paper_text)

    print(f"{original!r} → {result}")