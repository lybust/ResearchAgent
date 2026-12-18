import pymupdf
def read_pdf(file_path: str) -> str:
    doc = pymupdf.open(file_path)

    full_text = ""

    for page in doc:
        full_text += page.get_text()

    doc.close()

    return full_text

def read_pdf_structure(file_path: str) -> list[dict]:
    """
    读取 PDF，提取每一行文字及其排版信息。
    """

    results = []
    line_number = 0

    with pymupdf.open(file_path) as doc:

        for page_number, page in enumerate(doc, start=1):

            data = page.get_text("dict")

            for block in data["blocks"]:

                if "lines" not in block:
                    continue

                for line in block["lines"]:

                    spans = line["spans"]

                    if not spans:
                        continue

                    # 合并文本片段
                    text = "".join(
                        span["text"] for span in spans
                    ).strip()

                    if not text:
                        continue

                    line_number += 1

                    results.append({
                        "page": page_number,
                        "line": line_number,
                        "text": text,
                        "size": max(
                            span["size"] for span in spans
                        ),
                        "fonts": sorted(set(
                            span["font"] for span in spans
                        )),
                        "bbox": line["bbox"],
                        "direction": line["dir"],
                        "page_width": data["width"],
                        "page_height": data["height"]
                    })

    return results