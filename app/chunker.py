import re


def split_text(
    text: str,
    tokenizer,
    max_tokens: int = 400,
    overlap: int = 50
) -> list[str]:

    if not 0 <= overlap < max_tokens:
        raise ValueError("必须满足 0 <= overlap < max_tokens")

    if not text.strip():
        return []

    # 1. 获取 Token 对应的原始字符位置
    encoded = tokenizer(
        text,
        add_special_tokens=False,
        return_offsets_mapping=True,
        truncation=False,
        verbose=False
    )

    offsets = encoded["offset_mapping"]
    total_tokens = len(encoded["input_ids"])

    # 2. 较短的文本直接保留
    if total_tokens <= max_tokens:
        return [text]

    # 3. 识别句子结束位置
    sentence_ends = {
        match.end()
        for match in re.finditer(r"[.!?](?=\s|$)", text)
    }

    chunks = []
    start = 0

    # 4. 在长度限制内寻找合适的切分位置
    while start < total_tokens:

        end = min(start + max_tokens, total_tokens)

        if end < total_tokens:

            # 在文本块后半部分优先寻找句子边界
            for i in range(end, start + max_tokens // 2, -1):

                if offsets[i - 1][1] in sentence_ends:
                    end = i
                    break

        # 5. 从原始文本中提取内容
        char_start = offsets[start][0]
        char_end = offsets[end - 1][1]

        chunk = text[char_start:char_end]
        chunks.append(chunk)

        # 已到达文本末尾
        if end >= total_tokens:
            break

        # 6. 保留少量重叠内容
        start = max(start + 1, end - overlap)

    return chunks

def chunk_documents(
    documents: list[dict],
    tokenizer,
    max_tokens: int = 400,
    overlap: int = 50
) -> list[dict]:

    chunked_documents = []

    for document in documents:

        chunks = split_text(
            document["content"],
            tokenizer,
            max_tokens=max_tokens,
            overlap=overlap
        )

        for index, chunk in enumerate(chunks, start=1):

            # 复制原始文档的元数据
            metadata = document["metadata"].copy()

            # 添加文本块专属信息
            metadata["document_id"] = document["id"]
            metadata["chunk_index"] = index
            metadata["chunk_count"] = len(chunks)

            chunked_documents.append({
                "id": f"{document['id']}_chunk_{index}",
                "content": chunk,
                "metadata": metadata
            })

    return chunked_documents