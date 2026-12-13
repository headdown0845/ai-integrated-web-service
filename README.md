# AI & 데이터 분석 통합 웹서비스 (FastAPI + Streamlit)

## 1. 주요 구현 모듈
1. **Gemini 자동 답변 웹훅 (`POST /api/webhook/reply`)**: 외부 문의/댓글 수신 시 `gemini-3.5-flash-lite` 기반 자동 응대 생성
2. **데이터 분석(EDA) & Titanic ML (`GET /api/ml/eda`, `/api/ml/titanic`)**: PyData 2종(Titanic, USA Baby Names) EDA 및 6개 분류 모델 4대 지표(Recall, F1, AUROC, PR-AUC) 비교
3. **CNN 자동 객체 식별 & 분류 (`POST /api/vision/cnn`)**: 객체 영역 자동 탐지 + ResNet-18 기반 품종 판별 및 호버 HUD 시각화
4. **YOLO 다중 객체 탐지 (`POST /api/vision/yolo`)**: YOLOv8n 기반 다중 객체 탐지 및 인터랙티브 바운딩 박스 HUD
5. **RAG 문서 Q&A (`POST /api/rag/upload`, `/api/rag/ask`)**: PDF/TXT 문서 청킹 → `gemini-embedding-001` 벡터화(FAISS) → 근거 기반 질의응답

## 2. 프로젝트 파일 구조
```text
ai-integrated-web-service/
├── backend/
│   ├── main.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── routers/
│   │   ├── webhook.py
│   │   ├── ml.py
│   │   ├── vision.py
│   │   └── rag.py
│   └── services/
│       ├── ml_service.py
│       ├── cnn_service.py
│       ├── yolo_service.py
│       └── rag_service.py
├── frontend/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
└── README.md