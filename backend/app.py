import gradio as gr
import uvicorn
from main import app  # 기존 FastAPI 앱 불러오기

# Hugging Face 상태 체크용 기본 화면을 루트(/)에 연결 (기존 /api/... 및 /docs 경로는 그대로 유지됨)
with gr.Blocks() as demo:
    gr.Markdown("# 🚀 AI Integrated Web Service Backend")
    gr.Markdown("FastAPI 백엔드 서버가 정상 작동 중입니다. API 문서는 `/docs` 경로에서 확인할 수 있습니다.")

app = gr.mount_gradio_app(app, demo, path="/")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860)