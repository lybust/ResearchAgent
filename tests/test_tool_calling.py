from app.llm import chat_with_tools
from app.tools import TOOLS


messages = [
    {
        "role": "system",
        "content": (
            "你是一名科研论文分析助手。"
            "当用户询问论文相关知识时，"
            "请优先使用工具检索论文证据，"
            "并使用英文构造检索语句。"
        )
    },
    {
        "role": "user",
        "content": "小样本学习在CAD部件分割中有什么优势？"
    }
]

message = chat_with_tools(messages, TOOLS)

print("\n========== 模型文本回答 ==========\n")
print(message.content)

print("\n========== 模型工具调用 ==========\n")

if message.tool_calls:

    for tool_call in message.tool_calls:

        print("调用ID：", tool_call.id)
        print("工具名称：", tool_call.function.name)
        print("调用参数：", tool_call.function.arguments)
        print("-" * 60)

else:
    print("模型没有调用工具。")