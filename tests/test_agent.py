from app.agent import run_agent


question = """
请找到知识库中研究小样本学习与CAD部件分割的论文。

完整阅读该论文的 III. EXPERIMENTS 章节，
回答以下问题：

1. 使用了什么实验数据集？
2. 实验采用了哪些评价指标？
3. 有哪些能够明确确认的定量实验结果？
4. 实验结果反映了哪些方法优势和局限性？

重要结论必须附带证据引用。
不得编造实验数据。
"""

result = run_agent(
    question=question,
    max_rounds=5
)

print("\n========== Agent 最终回答 ==========\n")
print(result["answer"])

print("\n========== Agent 执行统计 ==========\n")
print("决策轮数：", result["rounds"])
print("工具调用次数：", result["tool_call_count"])
print("累计证据数量：", len(result["sources"]))
print("停止原因：", result["stop_reason"])

report = result["citation_report"]

print("\n========== 引用检查 ==========\n")
print("检查通过：", report["is_valid"])
print("有效引用：", report["valid_citations"])
print("无效引用：", report["invalid_citations"])
print("未使用引用：", report["unused_citations"])

print("\n========== 实际引用的论文证据 ==========\n")

for source in report["cited_sources"]:

    print(f"[{source['citation']}]")
    print("论文标题：", source["paper_title"])
    print("一级章节：", source["section"])
    print("二级小节：", source["subsection"])
    print("文本块ID：", source["chunk_id"])
    print("-" * 60)

# 统计实际引用了多少篇论文
paper_ids = {
    source["paper_id"]
    for source in report["cited_sources"]
}

print("\n========== 多论文分析统计 ==========\n")
print("实际引用论文数量：", len(paper_ids))
print("引用论文ID：", sorted(paper_ids))