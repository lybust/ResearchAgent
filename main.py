from app.agent import run_agent


def main():

    print("=" * 60)
    print("ResearchAgent —— 智能科研论文分析助手")
    print("输入 exit 退出程序")
    print("=" * 60)

    while True:

        question = input("\n请输入科研问题：").strip()

        if question.lower() == "exit":
            print("ResearchAgent 已退出。")
            break

        if not question:
            continue

        try:

            result = run_agent(
                question=question,
                max_rounds=5
            )

            print("\n========== Agent 回答 ==========\n")
            print(result["answer"])

            print("\n========== 执行统计 ==========")
            print("决策轮数：", result["rounds"])
            print("工具调用次数：", result["tool_call_count"])
            print("证据数量：", len(result["sources"]))
            print("引用检查：", result["citation_report"]["is_valid"])

        except Exception as e:

            print("任务执行失败：", e)


if __name__ == "__main__":
    main()