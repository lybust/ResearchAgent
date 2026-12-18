import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/ask"

st.set_page_config(
    page_title="ResearchAgent",
    page_icon="📚",
    layout="wide"
)

st.title("📚 ResearchAgent")
st.caption("基于 RAG 与 Tool Calling 的智能科研论文分析助手")

# 侧边栏
with st.sidebar:
    st.header("📚 知识库")

    try:
        response = requests.get(
            "http://127.0.0.1:8000/papers",
            timeout=10
        )
        response.raise_for_status()
        papers = response.json()

        st.metric("论文数量", len(papers))

        for paper in papers:
            with st.expander(paper["paper_title"]):
                st.write("论文 ID：", paper["paper_id"])
                st.write("文本块数量：", paper["chunk_count"])
                st.write("章节列表：")

                for section in paper["sections"]:
                    st.write(section)

    except requests.RequestException:
        st.warning("暂时无法获取知识库列表")

    st.divider()
    st.header("📄 论文上传")

    uploaded_file = st.file_uploader(
        "选择 PDF 论文",
        type=["pdf"]
    )

    if st.button("导入知识库", disabled=uploaded_file is None):

        with st.spinner("正在解析论文并构建知识库……"):

            try:
                response = requests.post(
                    "http://127.0.0.1:8000/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    },
                    timeout=300
                )

                if response.status_code == 200:
                    result = response.json()

                    st.success("论文导入成功！")
                    st.write("论文标题：", result["paper_title"])
                    st.write("文档单元：", result["document_count"])
                    st.write("文本块数量：", result["chunk_count"])

                else:
                    st.error(
                        response.json().get("detail", "导入失败")
                    )

            except requests.exceptions.RequestException as e:
                st.error(f"请求失败：{e}")

    st.divider()
    st.header("⚙️ Agent 设置")

    max_rounds = st.slider(
        "最大决策轮数",
        min_value=1,
        max_value=5,
        value=5
    )

    st.divider()

    st.markdown("""
    ### 核心功能
    - 论文语义检索
    - 精确章节阅读
    - 多论文综合分析
    - 自主工具调用
    - 论文证据溯源
    """)

    if st.button("清空对话"):
        st.session_state.messages = []
        st.rerun()


# 初始化对话记录
if "messages" not in st.session_state:
    st.session_state.messages = []


# 展示历史消息
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if "result" in message:
            result = message["result"]

            with st.expander("查看 Agent 执行统计"):
                col1, col2, col3 = st.columns(3)

                col1.metric("决策轮数", result["rounds"])
                col2.metric("工具调用", result["tool_call_count"])
                col3.metric("证据数量", len(result["sources"]))

                st.write("停止原因：", result["stop_reason"])
                st.write(
                    "引用检查：",
                    result["citation_report"]["is_valid"]
                )

            with st.expander("查看论文证据来源"):
                for source in result["sources"]:
                    st.markdown(
                        f"**[{source['citation']}] "
                        f"{source['paper_title']}**"
                    )

                    st.write("章节：", source["section"])
                    st.write("小节：", source["subsection"])
                    st.write(source["content"])
                    st.divider()


# 用户输入
question = st.chat_input("请输入你的科研问题……")

if question and question.strip():

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.spinner("Agent 正在检索论文、分析证据并生成回答……"):

        try:
            response = requests.post(
                API_URL,
                json={
                    "question": question,
                    "max_rounds": max_rounds
                },
                timeout=300
            )

            response.raise_for_status()
            result = response.json()

            st.session_state.messages.append({
                "role": "assistant",
                "content": result["answer"],
                "result": result
            })

        except requests.exceptions.RequestException as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"请求失败：{e}"
            })

    st.rerun()