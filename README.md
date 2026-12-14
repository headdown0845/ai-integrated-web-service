# ⚡ AI Nexus | 클라우드 네이티브 통합 AI·데이터 분석 플랫폼

FastAPI 백엔드 마이크로서비스와 Streamlit 인터랙티브 프론트엔드를 분리 설계하여, **생성형 AI(LLM), 정형 데이터 머신러닝, 딥러닝 컴퓨터 비전(CNN · YOLO), 그리고 RAG 문서 질의응답**을 단일 플랫폼으로 통합한 풀스택 AI 웹 서비스입니다.

---

## 🌐 실시간 배포 링크 (Live Demo)

* **프론트엔드 웹 애플리케이션 (Streamlit Cloud):** `https://ai-integrated-web-service-ggipxnz2v8tytieurom5nb.streamlit.app/`
* **백엔드 API 명세서 (Hugging Face Spaces Swagger UI):** `https://headdown33-ai-integrated-backend.hf.space`

---

## 🧩 탑재된 5대 핵심 AI 엔진 및 주요 기능

### 🏠 통합 대시보드 (Home) & UI/UX
* **실시간 서버 헬스체크:** FastAPI `/openapi.json` 엔드포인트를 실시간 호출해 서버 온라인 상태, 왕복 응답 속도(ms), 활성 API 라우트 수를 KPI 카드로 모니터링합니다.
* **동적 다크/라이트 테마:** 사이드바 스위치를 통해 전체 화면 및 Plotly 차트 색상을 다크/라이트 모드로 즉시 전환할 수 있습니다.
* **원클릭 샘플 테스트:** 별도 데이터 준비 없이도 5개 모듈 전체를 즉시 시연할 수 있는 내장 샘플 데이터셋 및 테스트 버튼을 제공합니다.

### 1. 🤖 Gemini 지능형 웹훅(Webhook) 자동 응대
* 외부 채널(웹 문의, 블로그 댓글, 스마트스토어 Q&A, 고객센터)에서 유입되는 고객 문의를 수신하고 문맥을 분석해 맞춤형 자동 답변을 생성합니다.

### 2. 📊 PyData EDA & 6종 머신러닝 벤치마킹 + 생존 예측 시뮬레이터
* **탐색적 데이터 분석(EDA):** Titanic 승객 데이터 및 USA Baby Names(2010) 데이터셋의 핵심 통계와 분포를 시각화합니다.
* **6개 ML 모델 성능 비교:** Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, XGBoost, SVM 모델의 4대 평가지표(Recall, F1-score, AUROC, PR-AUC)를 비교해 최적 모델을 선정합니다.
* **실시간 생존 예측 시뮬레이터:** 객실 등급, 성별, 연령, 동반 가족 수, 운임 조건을 조절해 생존 확률과 요인별 기여도(Log-Odds)를 예측하고 Gemini AI 분석가 브리핑을 생성합니다.

### 3. 🔬 자동 객체 식별 & ResNet-18 정밀 분류 대시보드
* 이미지 내 주요 피사체를 자동 식별·크롭한 뒤 사전학습된 **ResNet-18** CNN으로 세부 클래스를 정밀 분류합니다.
* **심층 시각화:** 자동 크롭 피사체 비교 갤러리, 1위-2위 확신도 격차(Confidence Margin), Top-3 후보 클래스 확률 분포 차트, 영역별 화면 점유율 비교 차트 및 Gemini 비전 전문가 해설을 제공합니다.

### 4. 🎯 YOLOv8n 실시간 다중 객체 탐지 & 통계 대시보드
* **Ultralytics YOLOv8n** 모델과 인터랙티브 SVG HUD를 결합해 다중 객체의 바운딩 박스와 신뢰도 점수를 실시간 시각화합니다.
* **통계 대시보드:** 클래스별 객체 비율 도넛 차트, 개별 객체 신뢰도 비교 막대 차트(평균선 포함) 및 Gemini AI 장면 분석 브리핑을 제공합니다.

### 5. 📄 LangChain + Gemini RAG 문서 Q&A
* PDF 및 TXT 문서를 청킹(Chunking)한 뒤 `gemini-embedding-001`과 **FAISS VectorDB**에 인덱싱하여, 환각 없이 문서 원문 근거(Source Chunks) 기반의 정확한 질의응답을 수행합니다.

---

## 🛠️ 기술 스택 (Tech Stack)

| 구분 | 사용 기술 |
| :--- | :--- |
| **Frontend** | Python, Streamlit, Plotly, Custom HTML/SVG HUD, CSS Variables |
| **Backend** | FastAPI, Uvicorn, Pydantic, Python-Multipart |
| **AI / LLM / RAG** | Google Gemini API (`gemini-2.5-flash` / `gemini-embedding-001`), LangChain, FAISS |
| **ML / Vision** | PyTorch, Torchvision (`ResNet-18`), Ultralytics (`YOLOv8n`), Scikit-Learn, XGBoost, Pandas |
| **Infra / Deploy** | Docker, Docker Compose, GitHub, Hugging Face Spaces, Streamlit Community Cloud |

---

## 🚀 로컬 및 Docker 실행 방법

### 1. Docker Compose로 통합 실행
```bash
# 루트 경로에 .env 파일 생성 후 GEMINI_API_KEY 설정
docker-compose up --build