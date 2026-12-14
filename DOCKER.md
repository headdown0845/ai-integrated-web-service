# 🐳 Docker 컨테이너 아키텍처 및 빌드·실행 가이드

**AI Nexus** 프로젝트의 백엔드(`FastAPI`)와 프론트엔드(`Streamlit`)를 독립된 Docker 컨테이너로 분리·빌드하고, 배포 아카이브(`.tar`)로 패키징한 구성 문서입니다.

---

## 1. 컨테이너 아키텍처 개요

무거운 AI 추론 모델(PyTorch, ResNet-18, YOLOv8n, FAISS)과 웹 UI(Streamlit, Plotly)의 실행 환경을 격리하고, 어떤 OS에서도 동일하게 구동되도록 **멀티 컨테이너 구조**로 설계했습니다.

```text
┌─────────────────────────────────────────────────────────────┐
│                   Host Machine (Docker Engine)              │
│                                                             │
│  ┌───────────────────────────┐   ┌───────────────────────┐  │
│  │  ai-integrated-frontend   │   │ ai-integrated-backend │  │
│  │  (Streamlit + Plotly)     │──►│ (FastAPI + AI Models) │  │
│  │  Port: 8501               │   │ Port: 8000            │  │
│  └───────────────────────────┘   └───────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Docker 이미지 및 아카이브(`.tar`) 명세

| 구분 | 이미지 이름 (`REPOSITORY:TAG`) | 아카이브 파일명 | Base Image | 내부 포트 | 필수 환경변수 |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Backend** | `ai-integrated-backend:latest` | `ai-integrated-backend.tar` | `python:3.10-slim` | `8000` | `GEMINI_API_KEY` |
| **Frontend** | `ai-integrated-frontend:latest` | `ai-integrated-frontend.tar` | `python:3.10-slim` | `8501` | `BACKEND_URL` |

---

## 3. 서비스별 Dockerfile 및 Compose 구성

### ① 백엔드 컨테이너 (`backend/Dockerfile`)
* **역할:** FastAPI REST API 서버 구동, Gemini LLM 연동, PyData EDA/ML 벤치마킹, ResNet-18 및 YOLOv8n 비전 추론, LangChain + FAISS RAG 파이프라인 처리.
* **주요 구성:**
  * `python:3.10-slim` 기반 경량 리눅스 환경 구성 및 OpenCV/PyTorch 실행에 필요한 시스템 라이브러리(`libgl1`, `libglib2.0-0` 등) 설치
  * `backend/requirements.txt` 패키지 설치 후 `uvicorn main:app --host 0.0.0.0 --port 8000`으로 서버 실행

### ② 프론트엔드 컨테이너 (`frontend/Dockerfile`)
* **역할:** Streamlit 웹 대시보드 구동, 다크/라이트 동적 테마 렌더링, HTML/SVG 비전 HUD, 타이타닉 생존 시뮬레이터 및 Plotly 분석 차트 시각화.
* **주요 구성:**
  * `python:3.10-slim` 기반 환경에 `frontend/requirements.txt` 설치
  * `streamlit run app.py --server.port 8501 --server.address 0.0.0.0`으로 대시보드 실행

### ③ 통합 오케스트레이션 (`docker-compose.yml`)
* 단일 명령어로 백엔드(`8000`)와 프론트엔드(`8501`) 네트워크를 연결하여 동시 빌드 및 실행합니다.
* `.env` 파일의 `GEMINI_API_KEY`를 백엔드 컨테이너에 안전하게 주입합니다.

---

## 4. 이미지 빌드 및 `.tar` 아카이브 추출 과정

로컬 개발 환경에서 소스코드 변경 사항(인터랙티브 시뮬레이터, YOLOv8·ResNet-18 시각화 대시보드, 다크/라이트 테마 등)을 모두 반영한 뒤 아래 절차로 이미지를 빌드하고 아카이브 파일로 추출했습니다.

```bash
# 1. 백엔드 Docker 이미지 빌드
docker build -t ai-integrated-backend ./backend

# 2. 프론트엔드 Docker 이미지 빌드 (최신 UI/시각화 모듈 포함)
docker build -t ai-integrated-frontend ./frontend

# 3. 오프라인 및 평가 환경 이식용 .tar 아카이브 파일 추출
docker save -o ai-integrated-backend.tar ai-integrated-backend
docker save -o ai-integrated-frontend.tar ai-integrated-frontend
```

---

## 5. 컨테이너 로드 및 실행 방법

### 방법 A. 제출된 `.tar` 이미지 아카이브로 실행
```bash
# 1. 아카이브 파일로부터 Docker 이미지 로드
docker load -i ai-integrated-backend.tar
docker load -i ai-integrated-frontend.tar

# 2. 로드된 이미지 목록 및 이름 확인
docker images

# 3. 백엔드 컨테이너 실행 (Port 8000)
docker run -d -p 8000:8000 \
  -e GEMINI_API_KEY="YOUR_GEMINI_API_KEY" \
  --name ai-backend \
  ai-integrated-backend:latest

# 4. 프론트엔드 컨테이너 실행 (Port 8501)
docker run -d -p 8501:8501 \
  -e BACKEND_URL="[http://host.docker.internal:8000](http://host.docker.internal:8000)" \
  --name ai-frontend \
  ai-integrated-frontend:latest
```

### 방법 B. 소스코드에서 `docker-compose`로 직접 빌드·실행
```bash
# 프로젝트 루트에 .env 파일(GEMINI_API_KEY 포함) 생성 후 실행
docker-compose up --build
```

* **프론트엔드 웹 대시보드:** `http://localhost:8501`
* **백엔드 API 명세(Swagger UI):** `http://localhost:8000/docs`

---

## 6. 빌드 트러블슈팅 기록

* **발생 이슈:** 프론트엔드 이미지 재빌드 중 `write /var/lib/desktop-containerd/daemon/io.containerd.metadata.v1.bolt/meta.db: read-only file system` 오류 발생.
* **원인 분석:** Windows WSL2 기반 Docker Desktop 가상 디스크가 절전 복귀 과정에서 파일시스템 보호용 읽기 전용(Read-Only) 상태로 전환됨.
* **해결 조치:** Docker Desktop 종료 후 `wsl --shutdown` 명령어로 WSL 가상 머신을 완전히 재시작하여 파일시스템 잠금을 해제하고, 이미지 재빌드 및 `ai-integrated-frontend.tar` 추출을 정상 완료함.