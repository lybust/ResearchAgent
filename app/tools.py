from app.retriever import retrieve
from app.vector_store import collection


def search_papers(
    query: str,
    top_k: int = 5,
    paper_id: str | None = None,
    content_type: str | None = None
) -> list[dict]:

    results = retrieve(
        query=query,
        top_k=top_k,
        paper_id=paper_id,
        content_type=content_type
    )

    return results

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_papers",
            "description": (
                "从科研论文知识库中检索与问题相关的证据。"
                "支持全局检索、指定论文检索和摘要或正文检索。"
                "为了提高检索准确率，请使用英文检索语句。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "用于语义检索的英文查询语句"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "需要返回的证据数量",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 10
                    },
                    "paper_id": {
                        "type": "string",
                        "description": "指定论文ID，不传则检索全部论文"
                    },
                    "content_type": {
                        "type": "string",
                        "enum": ["abstract", "body"],
                        "description": "限定检索摘要或正文"
                    }
                },
                "required": ["query"],
                "additionalProperties": False
            }
        }
    }
]

# 工具注册表
TOOL_REGISTRY = {
    "search_papers": search_papers
}


def execute_tool(name: str, arguments: dict):

    # 检查工具是否存在
    if name not in TOOL_REGISTRY:
        raise ValueError(f"未知工具：{name}")

    # 获取对应的 Python 函数
    tool_function = TOOL_REGISTRY[name]

    # 执行工具
    return tool_function(**arguments)

def list_papers() -> list[dict]:

    records = collection.get(
        include=["metadatas"]
    )

    papers = {}

    for metadata in records["metadatas"]:

        paper_id = metadata["paper_id"]

        if paper_id not in papers:

            papers[paper_id] = {
                "paper_id": paper_id,
                "paper_title": metadata["paper_title"],
                "source": metadata["source"],
                "chunk_count": 0,
                "sections": set()
            }

        papers[paper_id]["chunk_count"] += 1

        papers[paper_id]["sections"].add(
            metadata["section"]
        )

    # 将集合转换为列表，便于JSON序列化
    for paper in papers.values():

        paper["sections"] = sorted(
            paper["sections"]
        )

    return list(papers.values())

TOOLS.append({
    "type": "function",
    "function": {
        "name": "list_papers",
        "description": (
            "获取知识库中所有论文的标题、论文ID、"
            "章节列表和文本块数量。"
            "当需要了解知识库范围、确定论文ID、"
            "比较多篇论文或分析全部论文时，"
            "优先调用此工具。"
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    }
})

TOOL_REGISTRY["list_papers"] = list_papers


def get_paper_section(
    paper_id: str,
    section: str,
    subsection: str | None = None
) -> list[dict]:

    # 1. 构建查询条件
    conditions = [
        {"paper_id": paper_id},
        {"section": section}
    ]

    if subsection:
        conditions.append({
            "subsection": subsection
        })

    # 2. 直接读取数据库
    records = collection.get(
        where={"$and": conditions},
        include=["documents", "metadatas"]
    )

    # 3. 整理返回结果
    results = []

    for index, chunk_id in enumerate(records["ids"]):

        results.append({
            "id": chunk_id,
            "content": records["documents"][index],
            "metadata": records["metadatas"][index]
        })

    # 4. 恢复论文原始章节顺序
    results.sort(
        key=lambda item: (
            item["metadata"]["section_index"],
            item["metadata"]["chunk_index"]
        )
    )

    return results

TOOLS.append({
    "type": "function",
    "function": {
        "name": "get_paper_section",
        "description": (
            "精确获取指定论文的章节内容，"
            "按照论文原始顺序返回文本块。"
            "适用于深入阅读研究方法、实验结果、"
            "结论或其他已知章节。"
            "调用前应通过list_papers获取准确的"
            "论文ID和一级章节名称。"
            "当需要完整理解某个章节时，"
            "优先使用本工具，而不是反复进行语义检索。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "paper_id": {
                    "type": "string",
                    "description": "论文的准确ID"
                },
                "section": {
                    "type": "string",
                    "description": "准确的一级章节名称"
                },
                "subsection": {
                    "type": "string",
                    "description": (
                        "准确的二级小节名称，"
                        "不传则获取整个一级章节"
                    )
                }
            },
            "required": ["paper_id", "section"],
            "additionalProperties": False
        }
    }
})

TOOL_REGISTRY["get_paper_section"] = get_paper_section