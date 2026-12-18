from pathlib import Path

from app.document_builder import build_documents
from app.chunker import chunk_documents
from app.embedding import model, get_embeddings
from app.vector_store import add_chunks, collection


def import_paper(pdf_path: str) -> dict:

    path = Path(pdf_path)

    if not path.is_file():
        raise FileNotFoundError(f"文件不存在：{pdf_path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("目前仅支持 PDF 文件")

    # 1. 解析论文
    documents = build_documents(pdf_path)

    if not documents:
        raise ValueError("未提取到有效的论文内容")

    # 2. 检查正文是否成功解析
    body_documents = [
        document for document in documents
        if document["metadata"]["content_type"] == "body"
    ]

    if not body_documents:
        raise ValueError(
            "未识别到有效正文，当前仅支持 IEEE 格式的论文"
        )

    # 3. 文本切块
    chunks = chunk_documents(documents, model.tokenizer)

    if not chunks:
        raise ValueError("未生成有效文本块")

    # 4. 向量化
    texts = [chunk["content"] for chunk in chunks]
    embeddings = get_embeddings(texts)

    # 5. 获取已有记录
    paper_id = path.stem

    old_records = collection.get(
        where={"paper_id": paper_id},
        include=[]
    )

    old_ids = set(old_records["ids"])
    new_ids = {chunk["id"] for chunk in chunks}

    # 6. 写入知识库
    add_chunks(chunks, embeddings)

    # 7. 清理过期记录
    stale_ids = old_ids - new_ids

    if stale_ids:
        collection.delete(ids=list(stale_ids))

    # 8. 返回导入结果
    return {
        "status": "success",
        "paper_id": paper_id,
        "paper_title": documents[0]["metadata"]["paper_title"],
        "source": path.name,
        "document_count": len(documents),
        "chunk_count": len(chunks),
        "removed_count": len(stale_ids)
    }