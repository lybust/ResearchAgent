from app.tools import get_paper_section


results = get_paper_section(
    paper_id="2207.01218v2",
    section="III. EXPERIMENTS"
)

print("\n========== 实验章节获取测试 ==========\n")

print("文本块数量：", len(results))

total_chars = 0

for result in results:

    metadata = result["metadata"]

    total_chars += len(result["content"])

    print("\n文本块ID：", result["id"])
    print("一级章节：", metadata["section"])
    print("二级小节：", metadata["subsection"])
    print("文档单元序号：", metadata["section_index"])
    print("文本块序号：", metadata["chunk_index"])
    print("正文预览：", result["content"][:200])
    print("-" * 60)

print("\n章节累计字符数：", total_chars)