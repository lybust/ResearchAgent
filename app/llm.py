import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise RuntimeError("没有找到 DEEPSEEK_API_KEY，请检查 .env 文件。")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)
def chat_with_deepseek(messages: list[dict[str, str]]) -> str:
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=messages
    )

    return response.choices[0].message.content or ""

def chat_with_tools(
    messages: list[dict],
    tools: list[dict]
):
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    return response.choices[0].message