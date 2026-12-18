from app.retriever import retrieve


def print_results(title, results):
    print(f"\n========== {title} ==========")
    print("检索结果数量：", len(results))

    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\n结果 {index}")
        print("论文标题：", metadata["paper_title"])
        print("论文ID：", metadata["paper_id"])
        print("一级章节：", metadata["section"])
        print("二级小节：", metadata["subsection"])
        print("内容类型：", metadata["content_type"])
        print("向量距离：", round(result["distance"], 4))
        print("正文预览：", result["content"][:300])
        print("-" * 60)


# 测试1：全局语义检索
results = retrieve(
    query="CAD point cloud segmentation",
    top_k=5
)

print_results("全局语义检索", results)


# 测试2：指定论文检索
results = retrieve(
    query="Few-shot learning",
    paper_id="2207.01218v2",
    top_k=3
)

print_results("指定论文检索", results)


# 测试3：仅检索摘要
results = retrieve(
    query="Deep learning for CAD",
    content_type="abstract",
    top_k=2
)

print_results("摘要检索", results)


# 测试4：组合条件检索
results = retrieve(
    query="Few-shot learning",
    paper_id="2207.01218v2",
    content_type="body",
    top_k=3
)

print_results("组合条件检索", results)