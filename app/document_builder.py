from pathlib import Path
import re

from app.pdf_reader import read_pdf, read_pdf_structure
from app.preprocessor import (
    extract_paper_title,
    extract_abstract,
    split_document_into_sections,
    clean_text
)


def build_documents(pdf_path: str) -> list[dict]:

    # 1. 获取文件信息
    path = Path(pdf_path)
    paper_id = path.stem
    source = path.name

    # 2. 读取论文
    paper_text = read_pdf(pdf_path)
    structured_lines = read_pdf_structure(pdf_path)

    # 3. 提取标题和摘要
    paper_title = extract_paper_title(structured_lines)
    abstract = extract_abstract(structured_lines)

    # 4. 拆分章节（内部已经包含正文清洗）
    sections = split_document_into_sections(paper_text)
        # 章节识别失败时，降级为全文解析
    if not sections:
        abstract = ""

        reference_match = re.search(
            r"(?im)^\s*(?:(?:[IVXLCDM]+|\d+)\.?\s+)?References\s*$",
            paper_text
        )

        body_text = paper_text

        if reference_match:
            body_text = paper_text[:reference_match.start()]

        body_text = clean_text(body_text, paper_text)

        if body_text:
            sections = [
                {
                    "section": "FULL_TEXT",
                    "subsection": "",
                    "content": body_text
                }
            ]

    documents = []

    # 5. 构建摘要文档
    if abstract:
        documents.append({
            "id": f"{paper_id}_abstract",
            "content": clean_text(abstract, paper_text),
            "metadata": {
                "paper_id": paper_id,
                "paper_title": paper_title,
                "source": source,
                "section": "ABSTRACT",
                "subsection": "",
                "section_index": 0,
                "content_type": "abstract"
            }
        })

    # 6. 构建正文文档
    for index, section in enumerate(sections, start=1):

        documents.append({
            "id": f"{paper_id}_{index}",
            "content": section["content"],
            "metadata": {
                "paper_id": paper_id,
                "paper_title": paper_title,
                "source": source,
                "section": section["section"],
                "subsection": section["subsection"] or "",
                "section_index": index,
                "content_type": "body"
            }
        })

    return documents