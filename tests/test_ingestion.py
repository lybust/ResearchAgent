from pathlib import Path

from app.ingestion import import_paper
from app.vector_store import collection, get_collection_count


# 1. 获取 data 文件夹中的所有 PDF
pdf_files = sorted(Path("data").glob("*.pdf"))

print("发现论文数量：", len(pdf_files))
print("导入前数据库数量：", get_collection_count())


# 2. 逐篇导入论文
for pdf_path in pdf_files:

    print("\n========== 正在导入论文 ==========")
    print("文件名称：", pdf_path.name)

    try:
        result = import_paper(str(pdf_path))

        for key, value in result.items():
            print(f"{key}: {value}")

    except Exception as e:
        print("导入失败：", e)


# 3. 统计知识库中的论文
records = collection.get(include=["metadatas"])

papers = {}

for metadata in records["metadatas"]:

    paper_id = metadata["paper_id"]

    if paper_id not in papers:
        papers[paper_id] = {
            "title": metadata["paper_title"],
            "chunk_count": 0
        }

    papers[paper_id]["chunk_count"] += 1


# 4. 输出知识库统计
print("\n========== 知识库统计 ==========\n")

print("论文总数：", len(papers))
print("文本块总数：", get_collection_count())

for paper_id, paper in papers.items():

    print("-" * 60)
    print("论文 ID：", paper_id)
    print("论文标题：", paper["title"])
    print("文本块数量：", paper["chunk_count"])