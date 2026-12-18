from collections import Counter
from app.vector_store import collection

records = collection.get(
    where={"paper_id": "2104.00706v2"},
    include=["documents", "metadatas"]
)

print("文本块数量：", len(records["ids"]))

section_counts = Counter(
    metadata["section"]
    for metadata in records["metadatas"]
)

type_counts = Counter(
    metadata["content_type"]
    for metadata in records["metadatas"]
)

print("章节分布：", section_counts)
print("内容类型分布：", type_counts)

if records["documents"]:
    print("\n========== 第一个文本块 ==========")
    print(records["documents"][0])

    print("\n========== 最后一个文本块 ==========")
    print(records["documents"][-1])