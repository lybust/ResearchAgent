from app.rag import answer_question


question = (
    "What are the advantages of few-shot "
    "learning in CAD segmentation?"
)

result = answer_question(
    question=question,
    top_k=5
)

print("\n========== 用户问题 ==========\n")
print(result["question"])

print("\n========== AI 回答 ==========\n")
print(result["answer"])

print("\n========== 论文证据来源 ==========\n")

for source in result["sources"]:

    print(f"[{source['citation']}]")
    print("论文标题：", source["paper_title"])
    print("一级章节：", source["section"])
    print("二级小节：", source["subsection"])
    print("文本块ID：", source["chunk_id"])
    print("-" * 60)