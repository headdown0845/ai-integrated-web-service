# ⚡ AI Nexus | 클라우드 네이티브 통합 AI·데이터 분석 플랫폼

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n-00FFFF?style=flat-square)
![LangChain](https://img.shields.io/badge/LangChain-FAISS_RAG-1C3C3C?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

**FastAPI 백엔드 마이크로서비스**와 **Streamlit 인터랙티브 프론트엔드**를 분리 설계하여, **생성형 AI(LLM), 정형 데이터 머신러닝, 딥러닝 컴퓨터 비전(ResNet-18 · YOLOv8n), 그리고 RAG 문서 질의응답**을 단일 웹 서비스로 통합한 풀스택 AI 플랫폼입니다.

---

## 🌐 실시간 배포 링크 (Live Demo)

* **프론트엔드 웹 애플리케이션 (Streamlit Cloud):** `https://ai-integrated-web-service-ggipxnz2v8tytieurom5nb.streamlit.app/`
* **백엔드 API 명세서 (Hugging Face Spaces Swagger UI):** `https://headdown33-ai-integrated-backend.hf.space`
* **GitHub 소스코드 저장소:** `https://github.com/headdown0845/ai-integrated-web-service`

---

## 🏗️ 시스템 아키텍처 (System Architecture)

```text
┌──────────────────────────────────────────────────────────────────────────┐
│                  Frontend (Streamlit Cloud / Docker :8501)               │
│  ┌──────────────┐  ┌──────────────────┐  ┌────────────────────────────┐  │
│  │ Home 통합관제│  │ Dynamic Theme    │  │ Interactive SVG Vision HUD │  │
│  │   체크/샘플│  │ (Dark / Light)   │  │ & Plotly 심층 분석 차트    │  │
│  └──────┬───────┘  └────────┬─────────┘  └─────────────┬──────────────┘  │
└─────────┼───────────────────┼──────────────────────────┼─────────────────┘
          │                   │ REST API (JSON / Multipart)
          ▼                   ▼
┌──────────────────────────────────────────────────────────────────────────┐
│               Backend (Hugging Face Spaces / Docker :8000)               │
│                                FastAPI                                   │
│  ┌─────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐  │
│  │ Gemini 2.5  │ │ Scikit-Learn │ │  ResNet-18   │ │ LangChain + FAISS│  │
│  │   Webhook   │ │ & XGBoost ML │ │  & YOLOv8n   │ │  Vector RAG Q&A  │  │
│  └─────────────┘ └──────────────┘ └──────────────┘ └──────────────────┘  │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 🧩 구현 기능 상세 (Key Features)

### 🏠 통합 대시보드 (Home) 및 공통 UI/UX (`ui_theme.py`, `sample_data.py`)
* **실시간 백엔드 헬스체크:** FastAPI `/openapi.json` 엔드포인트를 실시간 호출하여 서버 온라인 상태, 왕복 응답 지연시간(ms), 활성 API 엔드포인트 수를 KPI 카드로 모니터링합니다.
* **동적 다크/라이트 테마:** 사이드바 테마 스위치를 통해 전체 CSS 팔레트와 Plotly 시각화 차트의 색상을 다크/라이트 모드로 실시간 동기화합니다.
* **원클릭 샘플 테스트 환경:** 별도의 로컬 파일 준비 없이도 5개 모듈 전체를 즉시 시연할 수 있도록 고객 문의 시나리오, 비전 테스트 이미지, RAG 샘플 문서를 내장했습니다.
<img width="2880" height="1322" alt="image" src="https://github.com/user-attachments/assets/69df50c4-2b6a-4083-ad95-1611e3a8b4f0" />


### 1. 🤖 Gemini 지능형 웹훅(Webhook) 자동 응대 (`/api/webhook/reply`)
* 외부 채널(웹 문의, 블로그 댓글, 스마트스토어 Q&A, 고객센터)에서 유입되는 고객 문의를 시뮬레이션하고 문맥을 분석해 맞춤형 자동 답변을 생성합니다.
* LLM 응답 객체에서 순수 텍스트만 정제하는 파싱 파이프라인(`extract_clean_text`)과 원본 JSON 페이로드 뷰어를 제공합니다.

<img width="2860" height="1324" alt="image" src="https://github.com/user-attachments/assets/43101d32-fb06-4f53-8c6c-c64386741faf" />


### 2. 📊 PyData EDA · 6종 ML 벤치마크 · 실시간 생존 예측 시뮬레이터 (`titanic_simulator.py`)
* **탐색적 데이터 분석(EDA):** Titanic 승객 데이터셋과 USA Baby Names(2010) 데이터셋의 핵심 통계 및 분포 차트를 원클릭으로 생성합니다.
* **6개 머신러닝 모델 비교:** `Logistic Regression`, `Decision Tree`, `Random Forest`, `Gradient Boosting`, `XGBoost`, `SVM` 모델의 4대 평가지표(`Recall`, `F1-score`, `AUROC`, `PR-AUC`)를 비교하여 최적 모델을 자동 선정합니다.
* **실시간 생존 예측 시뮬레이터:** 객실 등급(Pclass), 성별, 연령, 동반 가족 수(SibSp/Parch), 운임(Fare)을 슬라이더와 입력창으로 조절하면 실시간 생존 확률, 요인별 기여도(Log-Odds) 차트, 그리고 Gemini AI 데이터 분석가 브리핑을 제공합니다.

<img width="2880" height="1406" alt="image" src="https://github.com/user-attachments/assets/4ae4b270-10da-4fb7-bd96-e2986b6bbc95" />


### 3. 🔬 자동 객체 식별 & ResNet-18 정밀 분류 대시보드 (`cnn_analytics.py`)
* 이미지 내 주요 피사체 영역(`bbox`)을 자동 식별한 뒤 사전학습된 **ResNet-18** CNN으로 세부 클래스를 정밀 분류합니다.
* **인터랙티브 SVG HUD:** 이미지 위 탐지 영역에 마우스를 올리면 바운딩 박스와 영역별 Top-3 확률 툴팁이 실시간으로 표시됩니다.
* **심층 분류 분석 대시보드:**
  * **4대 핵심 KPI:** 전체 이미지 대표 예측, 1위-2위 확신도 격차(`Confidence Margin`), 판별 확신 등급 배지, 자동 식별 피사체 수.
  * **자동 크롭(Crop) 비교 갤러리:** 배경 노이즈를 제거한 개별 크롭 썸네일과 전체 이미지 대비 신뢰도 상승폭(`+Δ%p`)을 비교합니다.
  * **확률 및 점유율 차트:** 전체 이미지와 개별 크롭 영역을 전환하며 보는 Top-3 후보 확률 가로 막대 차트, 영역별 신뢰도 vs 화면 면적 점유율(%) 비교 차트, Gemini AI 비전 전문가 해설 브리핑을 제공합니다.

  <img width="2866" height="1434" alt="image" src="https://github.com/user-attachments/assets/8d033c8b-2b70-4d4e-ae76-7efd093ce49d" />


### 4. 🎯 YOLOv8n 다중 객체 탐지 & 통계 대시보드 (`yolo_analytics.py`)
* **Ultralytics YOLOv8n** 모델과 신뢰도 임계값(`Confidence Threshold`) 슬라이더를 결합해 이미지 속 다중 객체를 실시간 탐지합니다.
* **탐지 통계 대시보드:** 탐지된 객체 클래스별 비율 도넛 차트, 개별 객체 신뢰도 비교 막대 차트(평균 신뢰도 기준선 포함), 그리고 Gemini AI 장면 분석 브리핑을 제공합니다.

<img width="2866" height="1236" alt="image" src="https://github.com/user-attachments/assets/f59f05a8-a5ed-4ade-a3f6-728865d3e691" />


### 5. 📄 LangChain + Gemini RAG 문서 Q&A (`/api/rag/upload`, `/api/rag/ask`)
* PDF 및 TXT 문서를 청킹(Chunking)한 뒤 `gemini-embedding-001` 임베딩과 **FAISS VectorDB**에 인덱싱합니다.
* 질문 입력 시 벡터 유사도 검색을 거쳐 문서 원문 기반의 정확한 답변을 생성하며, 환각 방지를 위해 답변 근거로 활용된 **원문 청크(Source Chunks) 출처**를 함께 표시합니다.

<img width="2880" height="1382" alt="image" src="https://github.com/user-attachments/assets/0a47366b-3fb7-4735-874b-f6a7adf5f892" />


---

## 📁 프로젝트 구조 (Project Structure)

```text
ai-integrated-web-service/
├── backend/
│   ├── main.py                  # FastAPI 애플리케이션 및 5대 모듈 API 라우터
│   ├── ml_service.py            # PyData EDA 및 6종 ML 모델 학습·평가 엔진
│   ├── vision_service.py        # ResNet-18 정밀 분류 및 YOLOv8n 객체 탐지 엔진
│   ├── rag_service.py           # LangChain + FAISS + Gemini 임베딩 RAG 파이프라인
│   ├── requirements.txt         # 백엔드 Python 패키지 의존성
│   └── Dockerfile               # 백엔드 컨테이너 빌드 명세
├── frontend/
│   ├── app.py                   # Streamlit 메인 엔트리포인트 및 SVG HUD 렌더러
│   ├── ui_theme.py              # 다크/라이트 동적 CSS 테마 및 Home 통합 대시보드
│   ├── sample_data.py           # 전 모듈 원클릭 시연용 내장 샘플 데이터셋
│   ├── titanic_simulator.py     # 타이타닉 실시간 생존 예측 시뮬레이터 및 AI 브리핑
│   ├── cnn_analytics.py         # ResNet-18 자동 크롭 갤러리 및 확률 분포 대시보드
│   ├── yolo_analytics.py        # YOLOv8n 객체 분포·신뢰도 차트 및 장면 브리핑
│   ├── requirements.txt         # 프론트엔드 Python 패키지 의존성
│   └── Dockerfile               # 프론트엔드 컨테이너 빌드 명세
├── .streamlit/
│   └── config.toml              # Streamlit 서버 및 동적 테마 설정
├── docker-compose.yml           # 백엔드·프론트엔드 통합 오케스트레이션 설정
└── README.md                    # 프로젝트 문서 및 실행 가이드
```

---

## 🛠️ 기술 스택 (Tech Stack)

| 구분 | 사용 기술 |
| :--- | :--- |
| **Frontend** | Python, Streamlit, Plotly, Custom HTML/SVG HUD, Dynamic CSS Variables |
| **Backend** | FastAPI, Uvicorn, Pydantic, Python-Multipart |
| **LLM & RAG** | Google Gemini API (`gemini-2.5-flash` / `gemini-embedding-001`), LangChain, FAISS, PyPDF |
| **ML & Vision** | PyTorch, Torchvision (`ResNet-18`), Ultralytics (`YOLOv8n`), Scikit-Learn, XGBoost, Pandas, Pillow |
| **Infra & Deploy** | Docker, Docker Compose, GitHub, Hugging Face Spaces, Streamlit Community Cloud |

---

## 🚀 로컬 및 Docker 실행 가이드

### 1. Docker Compose로 통합 실행
프로젝트 루트 경로에 `.env` 파일을 생성하고 `GEMINI_API_KEY=발급받은_API_키`를 입력한 뒤 실행합니다.
```bash
docker-compose up --build
```
* **프론트엔드 접속:** `http://localhost:8501`
* **백엔드 Swagger 문서:** `http://localhost:8000/docs`

### 2. Docker 아카이브(`.tar`) 파일 로드 및 실행
제출된 컨테이너 이미지 아카이브(`ai-integrated-backend.tar`, `ai-integrated-frontend.tar`)를 직접 로드하여 실행하는 방법입니다.
```bash
# 1. 이미지 아카이브 로드
docker load -i ai-integrated-backend.tar
docker load -i ai-integrated-frontend.tar

# 2. 백엔드 컨테이너 실행 (Port 8000)
docker run -d -p 8000:8000 -e GEMINI_API_KEY="YOUR_GEMINI_API_KEY" --name ai-backend ai-integrated-backend

# 3. 프론트엔드 컨테이너 실행 (Port 8501)
docker run -d -p 8501:8501 -e BACKEND_URL="[http://host.docker.internal:8000](http://host.docker.internal:8000)" --name ai-frontend ai-integrated-frontend
```
