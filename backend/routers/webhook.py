import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI

router = APIRouter()

class WebhookPayload(BaseModel):
    author: str
    channel: str = "웹 문의"
    content: str

@router.post("/reply")
async def generate_auto_reply(payload: WebhookPayload):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or "여기에" in api_key:
        raise HTTPException(status_code=500, detail=".env 파일에 GEMINI_API_KEY를 정확히 입력해 주세요.")

    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",  # 👈 여기만 변경!
            google_api_key=api_key,
            temperature=0.3,
        )
        prompt = (
            f"당신은 친절하고 전문적인 고객 응대 AI 에이전트입니다.\n"
            f"- 유입 채널: {payload.channel}\n"
            f"- 작성자: {payload.author}\n"
            f"- 문의/댓글 내용: {payload.content}\n\n"
            f"위 내용에 대해 공손하고 명확한 한국어 답변을 작성해 주세요."
        )
        response = llm.invoke(prompt)
        return {
            "status": "success",
            "author": payload.author,
            "channel": payload.channel,
            "original_content": payload.content,
            "ai_reply": response.content,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini API 호출 오류: {str(e)}")