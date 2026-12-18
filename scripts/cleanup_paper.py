from pathlib import Path
from app.vector_store import collection

paper_id = "2104.00706v2"

# 删除前统计
print("删除前知识库文本块数量：", collection.count())

# 获取错误论文的记录
records = collection.get(
    where={"paper_id": paper_id},
    include=[]
)

print("待删除文本块数量：", len(records["ids"]))

# 删除错误的向量数据
if records["ids"]:
    collection.delete(ids=records["ids"])

# 删除对应的本地 PDF
file_path = Path("data") / f"{paper_id}.pdf"

if file_path.exists():
    file_path.unlink()
    print("本地 PDF 已删除")

# 验证删除结果
remaining = collection.get(
    where={"paper_id": paper_id},
    include=[]
)

print("错误论文剩余文本块数量：", len(remaining["ids"]))
print("删除后知识库文本块数量：", collection.count())