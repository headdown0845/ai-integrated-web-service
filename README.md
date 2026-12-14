# ⚡ AI Nexus | 클라우드 네이티브 통합 AI·데이터 분석 플랫폼

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat-square&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.38+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.4+-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)
![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n-00FFFF?style=flat-square)
![LangChain](https://img.shields.io/badge/LangChain-0.3+-1C3C3C?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

**FastAPI 백엔드 마이크로서비스**와 **Streamlit 인터랙티브 프론트엔드**를 분리 설계하여, **생성형 AI(LLM 웹훅 응대), 정형 데이터 머신러닝, 딥러닝 컴퓨터 비전(ResNet-18 · YOLOv8n), 그리고 LangChain + FAISS RAG 문서 질의응답**을 단일 웹 서비스로 통합한 풀스택 AI 플랫폼입니다.

---

## 🌐 실시간 배포 링크 (Live Demo)

* **프론트엔드 웹 애플리케이션 (Streamlit Cloud):** `https://ai-integrated-web-service-ggipxnz2v8tytieurom5nb.streamlit.app/`
* **백엔드 API 명세서 (Hugging Face Spaces Swagger UI):** `https://headdown33-ai-integrated-backend.hf.space`
* **GitHub 소스코드 저장소:** `https://github.com/headdown0845/ai-integrated-web-service`

---

## 💻 개발 환경 및 기술 스택 (Development Environment)

### 1. 런타임 및 개발 환경
* **OS / Container:** Windows 11 (WSL2) / Linux (Docker Container `python:3.10-slim`)
* **Python Version:** `Python 3.10` 이상
* **Deployment:** Hugging Face Spaces (Backend Docker SDK), Streamlit Community Cloud (Frontend)

### 2. 주요 프레임워크 및 라이브러리 버전

| 구분 | 사용 기술 및 패키지 | 기준 버전 | 역할 |
| :--- | :--- | :--- | :--- |
| **Backend** | `fastapi`, `uvicorn`, `pydantic`, `python-multipart` | `fastapi>=0.115.0`, `pydantic>=2.0.0` | REST API 서버, 데이터 검증, 파일 업로드 처리 |
| **LLM & RAG** | `langchain`, `langchain-google-genai`, `faiss-cpu`, `pypdf` | `langchain>=0.3.0` | Gemini 2.5 Flash 연동, 문서 청킹 및 FAISS 벡터 검색 |
| **ML & Data** | `scikit-learn`, `xgboost`, `pandas`, `numpy` | `scikit-learn>=1.5.0`, `xgboost>=2.1.0` | PyData EDA 및 6종 분류 모델 학습·평가 |
| **Vision** | `torch`, `torchvision`, `ultralytics`, `pillow` | `torch>=2.4.0`, `ultralytics>=8.3.0` | ResNet-18 정밀 분류 및 YOLOv8n 다중 객체 탐지 |
| **Frontend** | `streamlit`, `plotly`, `requests`, `python-dotenv` | `streamlit>=1.38.0`, `plotly>=5.24.0` | 인터랙티브 대시보드, SVG HUD, 동적 차트 시각화 |

---

## 🏗️ 시스템 아키텍처 (System Architecture)

```text
┌──────────────────────────────────────────────────────────────────────────┐
│                  Frontend (Streamlit Cloud / Docker :8501)               │
│  ┌──────────────┐  ┌──────────────────┐  ┌────────────────────────────┐  │
│  │ Home 통합관제│  │ Dynamic Theme    │  │ Interactive SVG Vision HUD │  │
│  │ 헬스체크/샘플│  │ (Dark / Light)   │  │ & Plotly 심층 분석 차트    │  │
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

## ⚙️ 환경변수 설정 (Environment Variables)

보안을 위해 API 키는 소스코드에 하드코딩하지 않고 환경변수로 관리하며, `.env` 파일은 `.gitignore`에 등록하여 저장소에 업로드하지 않습니다.

### 1. 로컬 실행용 `.env` 설정
프로젝트 루트(`ai-integrated-web-service/.env`)에 아래 내용을 작성합니다.

```env
# [필수] Google AI Studio에서 발급받은 Gemini API 키
GEMINI_API_KEY=AIzaSyYourActualGeminiApiKeyHere

# [선택] 프론트엔드가 호출할 백엔드 API 기본 주소 (기본값: http://localhost:8000)
BACKEND_URL=http://localhost:8000
```

### 2. 클라우드 배포 환경변수 설정
* **Hugging Face Spaces (Backend):** `Settings` → `Variables and secrets` → `New secret`에 `GEMINI_API_KEY` 등록
* **Streamlit Community Cloud (Frontend):** `Manage app` → `Settings` → `Secrets`에 아래 형식으로 등록
  ```toml
  BACKEND_URL = "https://[본인의-허깅페이스-Direct-URL].hf.space"
  ```

---

## 🚀 설치 및 실행 방법 (Installation & Execution)

### 방법 A. 로컬 Python 가상환경으로 실행

1. **저장소 클론 및 가상환경 생성**
   ```bash
   git clone [https://github.com/headdown0845/ai-integrated-web-service.git](https://github.com/headdown0845/ai-integrated-web-service.git)
   cd ai-integrated-web-service

   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

2. **백엔드 및 프론트엔드 의존성 설치**
   ```bash
   pip install -r backend/requirements.txt
   pip install -r frontend/requirements.txt
   ```

3. **FastAPI 백엔드 서버 실행 (터미널 1)**
   ```bash
   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```
   * API 명세(Swagger UI): `http://localhost:8000/docs`

4. **Streamlit 프론트엔드 대시보드 실행 (터미널 2)**
   ```bash
   streamlit run frontend/app.py --server.port 8501
   ```
   * 웹 대시보드 접속: `http://localhost:8501`

---

### 방법 B. Docker Compose로 통합 실행
프로젝트 루트에 `.env` 파일을 생성한 뒤 아래 명령어로 두 컨테이너를 한 번에 빌드·실행합니다.
```bash
docker-compose up --build
```

### 방법 C. Docker 아카이브(`.tar`) 파일 로드 및 실행
```bash
# 1. 이미지 아카이브 로드
docker load -i ai-integrated-backend.tar
docker load -i ai-integrated-frontend.tar

# 2. 백엔드 컨테이너 실행 (Port 8000)
docker run -d -p 8000:8000 -e GEMINI_API_KEY="YOUR_GEMINI_API_KEY" --name ai-backend ai-integrated-backend

# 3. 프론트엔드 컨테이너 실행 (Port 8501)
docker run -d -p 8501:8501 -e BACKEND_URL="[http://host.docker.internal:8000](http://host.docker.internal:8000)" --name ai-frontend ai-integrated-frontend
```

---

## 📡 REST API 상세 명세 (API Specification)

| 메서드 | 엔드포인트 | 요청 형식 (`Request`) | 응답 형식 (`Response 200 OK`) | 설명 |
| :---: | :--- | :--- | :--- | :--- |
| `GET` | `/openapi.json` | 없음 | OpenAPI 스키마 JSON | 백엔드 서버 헬스체크 및 라우트 수 확인 |
| `POST` | `/api/webhook/reply` | JSON: `{"author", "channel", "content"}` | `{"ai_reply", "author", "channel"}` | 외부 채널 문의 수신 및 Gemini 자동 답변 생성 |
| `GET` | `/api/ml/eda` | 없음 | `{"titanic": {...}, "babynames": {...}}` | PyData 2종 데이터셋 탐색적 통계 분석 결과 반환 |
| `GET` | `/api/ml/titanic` | 없음 | `{"comparison": [...], "best_model": {...}}` | 6종 ML 모델 학습·평가 비교표 및 최적 모델 반환 |
| `POST` | `/api/vision/cnn` | `multipart/form-data` (`file`: JPG/PNG) | `{"predicted_class", "confidence", "top3", "regions"}` | 객체 영역 자동 탐지 및 ResNet-18 정밀 분류 |
| `POST` | `/api/vision/yolo` | `multipart/form-data` (`file`, `conf`: float) | `{"count", "width", "height", "detections"}` | YOLOv8n 다중 객체 탐지 좌표 및 신뢰도 반환 |
| `POST` | `/api/rag/upload` | `multipart/form-data` (`file`: PDF/TXT) | `{"filename", "page_count", "chunk_count"}` | 문서 청킹 및 FAISS 벡터 DB 인덱싱 |
| `POST` | `/api/rag/ask` | JSON: `{"question": str}` | `{"answer": str, "sources": [...]}` | 벡터 유사도 검색 기반 RAG 질의응답 및 출처 반환 |

### 주요 요청/응답 JSON 예시 (`POST /api/webhook/reply`)
* **Request:**
  ```json
  {
    "author": "김철수",
    "channel": "스마트스토어 Q&A",
    "content": "어제 주문한 상품은 언제쯤 발송될까요?"
  }
  ```
* **Response (`200 OK`):**
  ```json
  {
    "author": "김철수",
    "channel": "스마트스토어 Q&A",
    "ai_reply": "안녕하세요, 김철수 고객님! 주문해 주신 상품은 결제 완료 후 영업일 기준 1~2일 이내 순차 출고됩니다..."
  }
  ```

---

## 🛠️ AI 엔진 및 커스텀 툴 명세 (Tools & Engines)

각 모듈은 독립된 서비스 엔진으로 모듈화되어 있으며, 잘못된 입력이나 외부 API 오류 발생 시 서버 전체가 중단되지 않도록 예외 처리를 적용했습니다.

| 모듈 / 툴 이름 | 목적 | 입력값 (`Input`) | 반환값 (`Output`) | 예외 처리 및 안전 장치 |
| :--- | :--- | :--- | :--- | :--- |
| **Gemini Webhook Responder**<br>(`/api/webhook/reply`) | 유입 채널·작성자·문의 문맥을 파악해 고객 응대 답변 생성 | `author` (str), `channel` (str), `content` (str) | 정제된 순수 한글 응답 문자열 (`ai_reply`) | 필수 필드 누락 시 Pydantic `422` 반환, API 키·네트워크 오류 시 `500` 에러 메시지 안전 반환 |
| **PyData EDA & ML Benchmark**<br>(`ml_service.py`) | 내장 데이터셋 EDA 수행 및 6개 분류 모델 4대 지표 비교 | 내장 CSV 데이터셋 (`Titanic`, `Baby Names`) | 지표 비교 리스트 (`Recall`, `F1`, `AUROC`, `PR-AUC`) 및 최적 모델 | 결측치 자동 전처리(중앙값·최빈값 대치) 적용으로 학습 오류 방지 |
| **ResNet-18 Classifier**<br>(`vision_service.py`) | 이미지 내 주요 피사체 크롭 및 세부 클래스 정밀 분류 | 이미지 바이트 (`JPG`, `JPEG`, `PNG`) | 전체·영역별 `top3` 확률 리스트, `bbox` 좌표, 확신도 격차(`Margin`) | 미지원 파일 형식 차단, 0픽셀 바운딩 박스 클리핑 처리 |
| **YOLOv8n Object Detector**<br>(`vision_service.py`) | 다중 객체 위치 탐지 및 신뢰도 임계값 기반 필터링 | 이미지 바이트 + `conf` (`0.10 ~ 0.90`) | 탐지 객체 배열(`id`, `label`, `confidence`, `bbox`) 및 총 개수 | 탐지 결과 0건일 때 빈 배열 반환 및 UI 안내 문구 출력 |
| **LangChain FAISS RAG Retriever**<br>(`rag_service.py`) | 업로드된 문서를 벡터화하고 근거 청크 기반으로 질의응답 | 문서 파일(`PDF`, `TXT`) 및 질문 문자열(`question`) | 답변 텍스트(`answer`) 및 참조 원문 청크(`sources`) | 문서 미업로드 상태에서 질문 시 안내 메시지 반환, 임베딩 오류 포착 처리 |

---

## 🧪 테스트 및 검증 방법 (Testing & Verification)

### 1. 외부 플랫폼 없이 즉시 검증하는 방법
* **Streamlit 원클릭 샘플 테스트:** 별도 파일 준비 없이 웹 대시보드(`http://localhost:8501`)의 각 모듈 상단에 배치된 **원클릭 샘플 버튼**을 눌러 5개 모듈 전체를 즉시 시연·검증할 수 있습니다.
* **Swagger UI 대화형 테스트:** `http://localhost:8000/docs`에 접속해 각 엔드포인트의 `Try it out` 버튼으로 직접 요청을 전송할 수 있습니다.

### 2. `curl` 명령어를 이용한 API 정상/오류 테스트
```bash
# 1) 백엔드 서버 상태 확인 (200 OK)
curl -X GET "http://localhost:8000/openapi.json"

# 2) 웹훅 정상 요청 테스트 (200 OK)
curl -X POST "http://localhost:8000/api/webhook/reply" \
  -H "Content-Type: application/json" \
  -d '{"author": "홍길동", "channel": "웹 문의", "content": "배송 조회는 어디서 하나요?"}'

# 3) 웹훅 필수 필드 누락 오류 테스트 (422 Unprocessable Entity 반환 확인)
curl -X POST "http://localhost:8000/api/webhook/reply" \
  -H "Content-Type: application/json" \
  -d '{"author": "홍길동"}'

# 4) PyData EDA 및 6개 ML 모델 벤치마크 실행 테스트 (200 OK)
curl -X GET "http://localhost:8000/api/ml/eda"
curl -X GET "http://localhost:8000/api/ml/titanic"
```

### 3. Python `requests` 통합 테스트 스크립트 예시
```python
import requests

BASE_URL = "http://localhost:8000"

# 1. 정상 웹훅 응답 검증
res_ok = requests.post(
    f"{BASE_URL}/api/webhook/reply",
    json={"author": "테스터", "channel": "고객센터", "content": "환불 절차를 알려주세요."},
)
assert res_ok.status_code == 200 and "ai_reply" in res_ok.json()
print("[PASS] 정상 웹훅 응답:", res_ok.json()["ai_reply"][:50])

# 2. 잘못된 입력(필드 누락) 422 검증
res_err = requests.post(f"{BASE_URL}/api/webhook/reply", json={"author": "테스터"})
assert res_err.status_code == 422
print("[PASS] 잘못된 입력 422 검증 완료")
```

### 4. 알려진 제한사항 (Known Limitations)
* **인메모리 벡터 DB 휘발성:** 모듈 5(RAG)의 FAISS 벡터 인덱스는 백엔드 메모리상에 유지되므로, FastAPI 서버가 재시작되면 업로드했던 문서 인덱스가 초기화되어 재업로드가 필요합니다.
* **무료 클라우드 슬립 모드:** Hugging Face Spaces 무료 인스턴스는 일정 시간 요청이 없으면 절전 모드로 전환되며, 첫 요청 시 콜드 스타트로 인해 수 초의 대기 시간이 발생할 수 있습니다.
* **외부 플랫폼 자동 게시 미포함:** 본 서비스는 문의 수신과 AI 답변 초안 생성·검토를 범위로 하며, 실제 외부 쇼핑몰/SNS로의 자동 답글 게시(Write API)는 포함하지 않습니다.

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
└── README.md                    # 프로젝트 실행·API·테스트 통합 문서
```