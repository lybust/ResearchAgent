from app.document_builder import build_documents
from app.chunker import chunk_documents
from app.embedding import model, get_embeddings
import math
import time

pdf_path = "data/2402.17695v2.pdf"

# 1. 构建章节级文档
documents = build_documents(pdf_path)

# 2. 切块并绑定 Metadata
chunks = chunk_documents(documents, model.tokenizer)

# 3. 提取需要向量化的正文
texts = [chunk["content"] for chunk in chunks]

print("待向量化文本块数量：", len(texts))

# 4. 批量向量化
start_time = time.perf_counter()

embeddings = get_embeddings(texts)

elapsed_time = time.perf_counter() - start_time

# 5. 验证结果
print("\n========== Embedding 测试结果 ==========\n")

print("文本块数量：", len(chunks))
print("向量数量：", len(embeddings))
print("向量维度：", len(embeddings[0]))

print("数量是否一致：",
      len(chunks) == len(embeddings))

print("向量维度是否一致：",
      all(len(vector) == 384 for vector in embeddings))

print("向量数值是否有效：",
      all(
          math.isfinite(value)
          for vector in embeddings
          for value in vector
      ))

print("向量化耗时：", round(elapsed_time, 2), "秒")

print("第一个向量的前10个数值：")
print(embeddings[0][:10])