from app.rag import validate_citations

# 模拟知识库提供的三条证据
sources = [
    {"citation": "S1"},
    {"citation": "S2"},
    {"citation": "S3"}
]

# 构造不同的模型回答
test_cases = [
    ("正常引用", "该方法能够提高泛化能力。[S1][S2]"),
    ("虚假引用", "该方法能够提高泛化能力。[S1][S8]"),
    ("没有引用", "该方法能够提高泛化能力。"),
    ("重复引用", "提高泛化能力。[S1] 降低数据依赖。[S1]"),
    ("全部引用", "综合分析结果如下。[S1][S2][S3]")
]

for name, answer in test_cases:

    report = validate_citations(answer, sources)

    print(f"\n========== {name} ==========")
    print("模型回答：", answer)
    print("检查通过：", report["is_valid"])
    print("有效引用：", report["valid_citations"])
    print("无效引用：", report["invalid_citations"])
    print("未使用引用：", report["unused_citations"])