from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import webhook, ml, vision, rag  # 👈 rag 추가

app = FastAPI(title="AI & Data Analysis Integrated API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(webhook.router, prefix="/api/webhook", tags=["1. Gemini Webhook"])
app.include_router(ml.router, prefix="/api/ml", tags=["2. Data Analysis & ML"])
app.include_router(vision.router, prefix="/api/vision", tags=["3 & 4. CNN & YOLO"])
app.include_router(rag.router, prefix="/api/rag", tags=["5. RAG Q&A"])  # 👈 추가

@app.get("/health")
def health_check():
    return {"status": "백엔드 연결 성공!"}