from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.agent import run_agent
from pathlib import Path
from fastapi import UploadFile, File
from app.ingestion import import_paper
from app.tools import list_papers


app = FastAPI(
    title="ResearchAgent API",
    description="基于 RAG 和 Tool Calling 的科研论文分析助手",
    version="1.0.0"
)


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    max_rounds: int = Field(default=5, ge=1, le=5)


@app.get("/")
def home():
    return {
        "message": "ResearchAgent API is running"
    }


@app.post("/ask")
def ask(request: AskRequest):

    try:
        result = run_agent(
            question=request.question,
            max_rounds=request.max_rounds
        )

        return result

    except Exception as e:
        print("Agent 执行失败：", e)
        raise HTTPException(
            status_code=500,
            detail="Agent 执行失败，请检查服务端日志"
        )
@app.post("/upload")
def upload_paper(file: UploadFile = File(...)):

    filename = Path(file.filename or "").name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="目前仅支持 PDF 文件"
        )

    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

    file_path = data_dir / filename

    if file_path.exists():
        raise HTTPException(
            status_code=409,
            detail="同名论文已存在"
        )

    try:
        with open(file_path, "xb") as f:
            f.write(file.file.read())

    except FileExistsError:
        raise HTTPException(
            status_code=409,
            detail="同名论文已存在"
        )

    try:
        result = import_paper(str(file_path))
        return result

    except Exception as e:
        file_path.unlink(missing_ok=True)
        print("论文导入失败：", e)

        raise HTTPException(
            status_code=500,
            detail="论文导入失败，请检查论文格式和服务端日志"
        )

@app.get("/papers")
def get_papers():
    return list_papers()