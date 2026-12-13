from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel
from services.rag_service import answer_question, index_document

router = APIRouter()


class QuestionRequest(BaseModel):
    question: str


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    try:
        file_bytes = await file.read()
        return index_document(file.filename, file_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"문서 인덱싱 오류: {str(e)}")


@router.post("/ask")
async def ask_document(req: QuestionRequest):
    try:
        return answer_question(req.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG 질의응답 오류: {str(e)}")