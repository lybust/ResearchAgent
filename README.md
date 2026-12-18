# ResearchAgent

基于 RAG 与 Tool Calling 的智能科研论文分析助手。

## 1. 项目简介

ResearchAgent 是一个面向科研文献阅读与分析场景的 AI Agent 系统。

针对传统大模型在专业领域知识不足、长文档处理困难、

多论文综合分析能力有限以及回答缺乏可靠证据等问题，

本项目结合检索增强生成（RAG）与大模型工具调用（Tool Calling），

实现从 PDF 论文导入、知识库构建到自主检索、

综合分析和证据溯源的完整工作流程。

项目以 AI4CAD 领域的科研论文作为测试数据，

同时支持其他领域具有可提取文本的 PDF 文档。

## 2. 核心功能

- PDF 论文上传与自动导入

- 论文章节识别与结构化处理

- 非标准论文格式的全文解析兜底

- 基于 Token 的文本切分

- Embedding 向量化与持久化存储

- 论文语义检索与章节阅读

- Agent 自主决策与工具调用

- 多论文综合分析

- 回答证据引用与来源追踪

- 引用编号有效性检查

- 知识库管理与展示

- Agent 执行过程统计

- Web 可视化交互

## 3. 技术栈

| 技术 | 用途 |

| --- | --- |

| Python | 核心开发语言 |

| DeepSeek API | 大模型推理与工具调用 |

| PyMuPDF | PDF 文本及排版信息提取 |

| Sentence Transformers | 文本向量化 |

| BGE-small-en-v1.5 | Embedding 模型 |

| ChromaDB | 向量存储与语义检索 |

| FastAPI | 后端 API 服务 |

| Uvicorn | ASGI 服务运行 |

| Streamlit | Web 前端 |

| Requests | HTTP 请求 |

| Python-dotenv | 环境变量管理 |

## 4. 系统架构

```mermaid

flowchart TD

    A[用户] --> B[Streamlit 前端]

    B --> C[FastAPI 后端]

    C --> D[论文导入模块]

    C --> E[ResearchAgent]

    C --> N[知识库查询]

    D --> F[PDF 解析与清洗]

    F --> G[结构化处理与全文兜底]

    G --> H[Token 文本切分]

    H --> I[Embedding 向量化]

    I --> J[(ChromaDB)]

    E <--> K[DeepSeek LLM]

    E --> L[Tool Calling]

    L --> M[RAG 检索与论文阅读]

    M <--> J

    M --> E

    N --> J

    E --> O[答案生成与引用检查]

    O --> C

```

## 5. 核心技术实现

### 5.1 PDF 解析与知识库构建

使用 PyMuPDF 提取论文文本与排版信息，

识别论文标题、摘要及章节结构，并进行文本清洗。

针对不同论文排版格式导致的章节识别失败问题，

采用结构化解析与全文解析兜底相结合的策略：

- 能够识别章节时，按照章节组织文档。

- 无法可靠识别章节时，使用全文文本作为文档单元。

- 避免将缺少正文的解析结果作为正常论文导入。

在文档处理完成后，根据 Embedding 模型的 Token 长度限制

进行文本切分，并保留论文标题、章节、文本块 ID 等元数据。

最终将文本块及其向量写入 ChromaDB。

### 5.2 RAG 检索增强生成

通过向量检索获取与用户问题相关的论文证据，

将检索结果提供给大模型作为回答依据。

检索过程中保留论文与章节信息，

使生成结果能够追溯至知识库中的具体文本块。

### 5.3 Agent 自主决策

与固定检索流程的传统 RAG 不同，

ResearchAgent 支持大模型根据任务需求自主选择工具。

Agent 的基本执行流程：

1. 理解用户问题。

2. 判断当前需要获取的信息。

3. 选择并调用相应工具。

4. 获取论文证据。

5. 根据已有证据决定是否继续检索。

6. 在任务完成或达到决策轮数限制后生成答案。

通过最大决策轮数限制控制执行成本，

避免 Agent 无限制地重复调用工具。

### 5.4 多论文综合分析

支持从知识库中获取不同论文的相关证据，

用于比较研究方法、实验结果、技术优势及研究局限。

生成答案时要求区分：

- 论文作者的原始结论

- 基于论文证据的综合分析

- 尚未获得充分证据的信息

### 5.5 证据引用与幻觉控制

为检索获得的证据分配独立引用编号，

例如 [S1]、[S2]、[S3]。

通过引用检查判断答案中的引用编号

是否对应实际获得的证据。

当前引用检查主要验证编号有效性，

不代表已经验证每条结论与证据之间的语义一致性。

## 6. 项目目录

```text

ResearchAgent/

├── app/

│   ├── [agent.py](http://agent.py)              # Agent 决策与执行

│   ├── [tools.py](http://tools.py)              # Agent 工具定义

│   ├── [rag.py](http://rag.py)                # RAG 相关逻辑

│   ├── [retriever.py](http://retriever.py)          # 论文检索

│   ├── [llm.py](http://llm.py)                # 大模型接口

│   ├── [ingestion.py](http://ingestion.py)          # 论文导入流程

│   ├── pdf_[reader.py](http://reader.py)         # PDF 读取

│   ├── [preprocessor.py](http://preprocessor.py)       # 文档预处理

│   ├── document_[builder.py](http://builder.py)   # 文档构建

│   ├── [chunker.py](http://chunker.py)            # 文本切分

│   ├── [embedding.py](http://embedding.py)          # 文本向量化

│   └── vector_[store.py](http://store.py)       # 向量数据库

├── data/                     # 本地论文目录

├── tests/                    # 开发测试脚本

├── scripts/                  # 辅助维护脚本

├── [api.py](http://api.py)                    # FastAPI 后端入口

├── [frontend.py](http://frontend.py)               # Streamlit 前端入口

├── [main.py](http://main.py)                   # 命令行入口

├── .env.example              # 环境变量配置模板

├── .gitignore

├── requirements.txt

└── [README.md](http://README.md)

```

## 7. 安装与运行

当前项目开发环境为 Windows + Python 3.13。

### 7.1 创建虚拟环境

```powershell

python -m venv .venv

.\.venv\Scripts\Activate.ps1

```

### 7.2 安装依赖

```powershell

python -m pip install -r requirements.txt

```

### 7.3 配置 API Key

复制环境变量模板：

```powershell

Copy-Item .env.example .env

```

在 `.env` 中填写自己的 DeepSeek API Key：

```dotenv

DEEPSEEK_API_KEY=your_api_key

```

### 7.4 启动后端服务

```powershell

uvicorn api:app --host 127.0.0.1 --port 8000

```

API 接口文档：

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 7.5 启动前端服务

新建终端，激活虚拟环境：

```powershell

.\.venv\Scripts\Activate.ps1

```

启动 Streamlit：

```powershell

streamlit run [frontend.py](http://frontend.py)

```

浏览器访问：

[http://localhost:8501](http://localhost:8501)

### 7.6 使用系统

1. 在网页侧边栏上传 PDF 论文。

2. 点击导入知识库。

3. 查看知识库中的论文信息。

4. 输入科研问题。

5. 查看生成答案、执行统计与论文证据来源。

首次运行时可能需要联网下载 Embedding 模型。

## 8. API 接口

| 请求方式 | 接口 | 功能 |

| --- | --- | --- |

| POST | /ask | 执行 Agent 问答 |

| POST | /upload | 上传并导入论文 |

| GET | /papers | 获取知识库论文列表 |

## 9. 功能测试

项目开发过程中进行了以下功能测试：

| 测试场景 | 测试结果 |

| --- | --- |

| 标准章节格式论文导入 | 通过 |

| 非标准格式论文全文兜底 | 通过 |

| 向量数据库持久化 | 通过 |

| 论文语义检索 | 通过 |

| Agent 工具调用 | 通过 |

| 多论文综合分析 | 初步通过 |

| 实验数据提取 | 初步通过 |

| 错误前提与证据不足问题 | 初步通过 |

| PDF 网页上传 | 通过 |

| 知识库列表展示 | 通过 |

| 前后端接口通信 | 通过 |

以上为开发阶段的功能验证，

尚未建立大规模标准化评估数据集。

## 10. 当前局限性

- 复杂 PDF 排版可能影响章节识别与文本提取。

- 全文兜底模式无法提供精确的章节级定位。

- 尚未实现独立的图像、公式及表格结构解析。

- 英文 Embedding 模型的跨语言检索能力仍需系统评估。

- 引用编号有效不代表答案内容一定正确。

- Agent 的执行延迟受到模型响应速度及工具调用次数影响。

- 尚未完成大规模检索质量与回答准确率评估。

- 当前主要面向本地单用户使用场景。

## 11. 后续优化方向

- 更通用的 PDF 文档结构解析

- 混合检索与 Reranking

- RAG 与 Agent 自动化评估

- 更精细的证据定位与语义一致性验证

- 容器化部署

## 12. 项目目标

通过完整的 AI Agent 应用开发实践，

深入理解大模型 API、RAG、Embedding、向量数据库、

Tool Calling、Agent 决策机制以及前后端工程化开发，

构建具有实际使用价值的科研辅助系统。

## 项目运行展示（Demo）

### 1. 系统主界面

支持 PDF 论文上传、知识库管理、Agent 参数配置与科研问答。

![系统主界面](assets/overview.png)

### 2. 多论文综合分析

Agent 根据用户提出的科研问题，自主调用检索与章节阅读工具，

整合多篇论文的相关证据，生成结构化分析报告。

![多论文综合分析](assets/analysis.png)

### 3. Agent 执行统计与证据溯源

展示 Agent 执行统计及论文证据来源，帮助用户核查回答依据，

提高科研分析的透明度与可追溯性。

![执行统计与证据溯源](assets/evidence.png)