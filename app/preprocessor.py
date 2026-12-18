import re


def analyze_document_structure(text: str):
    """
    识别 IEEE 风格论文中的一级标题和二级标题。
    """

    lines = text.splitlines(keepends=True)

    headings = []
    position = 0
    in_references = False

    # 一级标题：罗马数字 + 全大写标题
    level1_pattern = re.compile(
        r"^([IVXLCDM]+)\.\s+([A-Z0-9 &,:()\-]+)$"
    )

    # 二级标题：大写字母 + 英文句点
    level2_pattern = re.compile(
        r"^([A-Z])\.\s+(.+)$"
    )

    # 参考文献标题
    reference_pattern = re.compile(
        r"^(?:[IVXLCDM]+\.\s+)?REFERENCES?$",
        re.IGNORECASE
    )

    for index, raw_line in enumerate(lines):

        line = raw_line.strip()
        current_position = position
        position += len(raw_line)

        # 跳过空行
        if not line:
            continue

        # 排除阿拉伯数字开头的内容
        if line[0].isdigit():
            continue

        # 识别参考文献标题
        if reference_pattern.fullmatch(line):

            in_references = True

            headings.append({
                "title": line,
                "number": None,
                "level": 1,
                "position": current_position,
                "end_position": position,
                "line": index + 1,
                "end_line": index + 1
            })
            continue

        # 识别一级标题
        match1 = level1_pattern.fullmatch(line)

        if match1:

            full_title = line
            next_index = index + 1

            # 检查跨行标题
            while next_index < len(lines):

                next_line = lines[next_index].strip()
                next_letters = re.findall(r"[A-Za-z]", next_line)

                if (
                    next_letters
                    and all(char.isupper() for char in next_letters)
                    and not level1_pattern.fullmatch(next_line)
                    and not level2_pattern.fullmatch(next_line)
                    and not reference_pattern.fullmatch(next_line)
                    and not next_line[0].isdigit()
                ):
                    full_title += " " + next_line
                    next_index += 1

                else:
                    break

            headings.append({
                "title": full_title,
                "number": match1.group(1),
                "level": 1,
                "position": current_position,
                "end_position": current_position + sum(
                    len(item) for item in lines[index:next_index]
                ),
                "line": index + 1,
                "end_line": next_index
            })

            continue

        # 参考文献之后停止识别二级标题
        if in_references:
            continue

        # 识别二级标题
        match2 = level2_pattern.fullmatch(line)

        if match2:

            title = match2.group(2)

            if (
                len(title) <= 100
                and "," not in title
                and '"' not in title
                and (
                    title[0].isupper()
                    or title[0].isdigit()
                )
            ):

                headings.append({
                    "title": line,
                    "number": match2.group(1),
                    "level": 2,
                    "position": current_position,
                    "end_position": position,
                    "line": index + 1,
                    "end_line": index + 1
                })

    return headings

def extract_paper_title(lines: list[dict]) -> str:
    """
    根据字号、文字方向和空间位置识别论文总标题。
    """

    # 1. 筛选第一页上方的水平文本
    candidates = [
        line for line in lines
        if line["page"] == 1
        and abs(line["direction"][0] - 1.0) < 0.01
        and abs(line["direction"][1]) < 0.01
        and line["bbox"][1] < line["page_height"] / 3
        and not line["text"].isdigit()
    ]

    if not candidates:
        return ""

    # 2. 找到字号最大的文本行
    first_line = max(
        candidates,
        key=lambda line: line["size"]
    )

    title_lines = [first_line]

    # 3. 检查后续文本行
    for line in candidates:

        previous = title_lines[-1]

        # 必须是相邻文本行
        if line["line"] != previous["line"] + 1:
            continue

        # 判断字号是否一致
        same_size = abs(
            line["size"] - previous["size"]
        ) < 0.5

        # 计算两行的水平中心
        center1 = (
            previous["bbox"][0] + previous["bbox"][2]
        ) / 2

        center2 = (
            line["bbox"][0] + line["bbox"][2]
        ) / 2

        same_center = abs(center1 - center2) < 10

        # 计算两行之间的垂直距离
        gap = line["bbox"][1] - previous["bbox"][3]

        close_enough = 0 <= gap < previous["size"]

        # 满足条件则合并
        if same_size and same_center and close_enough:
            title_lines.append(line)
        else:
            break

    # 4. 拼接完整论文标题
    return " ".join(
        line["text"] for line in title_lines
    )

def extract_abstract(lines: list[dict]) -> str:
    """
    自动识别并提取论文摘要。
    """

    abstract_lines = []
    in_abstract = False

    # 摘要起始标志
    start_pattern = re.compile(
        r"^Abstract\b\s*[-—–:.]?\s*",
        re.IGNORECASE
    )

    # 摘要结束标志
    end_pattern = re.compile(
        r"^(?:Index\s+Terms|Key\s*words)\b",
        re.IGNORECASE
    )

    # 一级章节标题
    level1_pattern = re.compile(
        r"^[IVXLCDM]+\.\s+[A-Z0-9 &,:()\-]+$"
    )

    for line in lines:

        text = line["text"].strip()

        if not in_abstract:

            match = start_pattern.match(text)

            if match:
                in_abstract = True

                # 去掉 Abstract 标识，保留摘要正文
                content = text[match.end():].strip()

                if content:
                    abstract_lines.append(content)

        else:

            # 判断摘要是否结束
            if (
                end_pattern.match(text)
                or level1_pattern.fullmatch(text)
            ):
                break

            abstract_lines.append(text)

    return " ".join(abstract_lines)

def split_document_into_sections(text: str) -> list[dict]:
    """
    根据标题位置拆分论文正文，并保留章节层级信息。
    """

    headings = analyze_document_structure(text)

    sections = []

    current_section = None
    current_subsection = None

    for index, heading in enumerate(headings):

        # 遇到参考文献标题，停止拆分正文
        if re.fullmatch(
            r"(?:[IVXLCDM]+\.\s+)?REFERENCES?",
            heading["title"],
            re.IGNORECASE
        ):
            break

        # 更新当前章节层级
        if heading["level"] == 1:

            current_section = heading["title"]
            current_subsection = None

        elif heading["level"] == 2:

            current_subsection = heading["title"]

        # 正文起点：当前标题结束位置
        start = heading["end_position"]

        # 正文终点：下一个标题起始位置
        if index + 1 < len(headings):
            end = headings[index + 1]["position"]
        else:
            end = len(text)

        # 提取正文
        content = clean_text(text[start:end], text)

        # 保存非空正文
        if content and current_section:

            sections.append({
                "section": current_section,
                "subsection": current_subsection,
                "content": content
            })

    return sections

def clean_text(text: str, paper_text: str) -> str:
    """
    清洗 PDF 文本中的换行和跨行断词。

    text：需要清洗的章节正文
    paper_text：整篇论文的原始文本
    """

    from wordfreq import zipf_frequency

    def restore_word(match):

        left = match.group(1)
        right = match.group(2)

        # 构造两种候选词
        joined = left + right
        hyphenated = left + "-" + right

        # 检查论文中是否出现过完整候选词
        joined_exists = bool(re.search(
            r"\b" + re.escape(joined) + r"\b",
            paper_text,
            re.IGNORECASE
        ))

        hyphenated_exists = bool(re.search(
            r"\b" + re.escape(hyphenated) + r"\b",
            paper_text,
            re.IGNORECASE
        ))

        # 1. 优先利用论文自身的词汇
        if hyphenated_exists:
            return hyphenated

        if joined_exists:
            return joined

        # 2. 利用英文词频辅助判断
        if zipf_frequency(joined.lower(), "en") >= 3.0:
            return joined

        # 3. 无法确定时保留连字符
        return hyphenated

    # 恢复跨行断词
    text = re.sub(
        r"([A-Za-z]+)-[ \t]*\r?\n[ \t]*([A-Za-z]+)",
        restore_word,
        text
    )

    # 将普通换行和连续空格统一为空格
    text = re.sub(r"\s+", " ", text)

    return text.strip()