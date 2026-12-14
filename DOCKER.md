# 🐳 Docker 이미지 명세 및 빌드·배포 

본 문서는 **AI Nexus** 통합 AI 웹서비스를 구성하는 백엔드(`ai-integrated-backend:latest`) 및 프론트엔드(`ai-integrated-frontend:latest`) **Docker 이미지의 상세 스펙, 내부 레이어 설계, `.tar` 아카이브 패키징, 이미지 로드 및 컨테이너 실행 절차**를 정리한 기술 문서입니다.

---

## 1. Docker 이미지 핵심 명세 (Image Specifications)

백엔드 추론 엔진과 프론트엔드 대시보드를 각각 독립된 단일 목적 Docker 이미지로 빌드하고, 오프라인 및 평가 환경에서도 즉시 이식할 수 있도록 표준 아카이브(`.tar`) 형태로 패키징했습니다.

| 구분 | 백엔드 이미지 (`Backend`) | 프론트엔드 이미지 (`Frontend`) |
| :--- | :--- | :--- |
| **이미지 이름 (`REPOSITORY:TAG`)** | `ai-integrated-backend:latest` | `ai-integrated-frontend:latest` |
| **제출 아카이브 파일명** | `ai-integrated-backend.tar` | `ai-integrated-frontend.tar` |
| **Base Image** | `python:3.10-slim` | `python:3.10-slim` |
| **타겟 아키텍처** | `linux/amd64` | `linux/amd64` |
| **노출 포트 (`EXPOSE`)** | `8000` | `8501` |
| **실행 엔트리포인트 (`CMD`)** | `uvicorn main:app --host 0.0.0.0 --port 8000` | `streamlit run app.py --server.port 8501 --server.address 0.0.0.0` |
| **필수 런타임 환경변수** | `GEMINI_API_KEY` | `BACKEND_URL` (기본값: `http://localhost:8000`) |
| **포함된 핵심 런타임 엔진** | FastAPI, PyTorch, ResNet-18, YOLOv8n, Scikit-Learn, XGBoost, LangChain, FAISS | Streamlit, Plotly, Pandas, Pillow, Custom SVG HUD & Theme Engine |

---

## 2. 이미지별 내부 레이어 및 설계 원칙 (Image Anatomy)

### ① `ai-integrated-backend:latest` (AI 추론 및 데이터 엔진 이미지)
무거운 딥러닝·머신러닝 라이브러리와 벡터 검색 엔진을 안정적으로 구동하기 위해 4단계 레이어 구조로 이미지를 구성했습니다.

1. **OS & Python 런타임 레이어 (`python:3.10-slim`):** 불필요한 GUI 패키지를 배제한 경량 Debian 기반 Python 3.10 환경을 채택하여 이미지 크기를 최적화했습니다.
2. **네이티브 시스템 라이브러리 레이어:** OpenCV(`cv2`) 및 PyTorch 비전 모델(ResNet-18, YOLOv8n)이 헤드리스(Headless) 리눅스 컨테이너 내부에서 정상 동작하도록 `libgl1`, `libglib2.0-0` 등 필수 시스템 의존성을 포함했습니다.
3. **AI/ML 패키지 레이어 (`backend/requirements.txt`):**
   * **웹 프레임워크:** `fastapi`, `uvicorn`, `python-multipart`
   * **생성형 AI & RAG:** `google-genai`, `langchain`, `langchain-community`, `faiss-cpu`, `pypdf`
   * **비전 & 정형 ML:** `torch`, `torchvision`, `ultralytics`, `scikit-learn`, `xgboost`, `pandas`, `numpy`
4. **애플리케이션 레이어 (`backend/`):** REST API 라우터, 전처리 파이프라인, 모델 추론 로직을 패키징했습니다.
5. **보안 격리 설계:** `GEMINI_API_KEY` 및 `.env` 파일은 이미지 레이어 내부에 포함(Bake)하지 않고, 컨테이너 실행 시 `-e` 옵션으로 주입하도록 설계하여 이미지 공유 시 API 키 유출을 원천 차단했습니다.

### ② `ai-integrated-frontend:latest` (인터랙티브 대시보드 이미지)
연산 부하가 큰 AI 모델을 배제하고 시각화 및 사용자 인터랙션에 집중한 경량 웹 클라이언트 이미지입니다.

1. **OS & Python 런타임 레이어 (`python:3.10-slim`):** 백엔드와 동일한 베이스 이미지를 사용하여 환경 일관성을 유지했습니다.
2. **시각화 및 UI 패키지 레이어 (`frontend/requirements.txt`):** `streamlit`, `plotly`, `pandas`, `pillow`, `requests` 등 데이터 시각화 및 API 통신 라이브러리만 선별 설치했습니다.
3. **애플리케이션 및 에셋 레이어 (`frontend/`):**
   * `app.py` (실시간 백엔드 헬스체크 및 통합 홈)
   * `pages/` (5대 AI 모듈 대시보드: 웹훅, 타이타닉 생존 시뮬레이터, ResNet-18 호버 HUD & 크롭 비교, YOLOv8n 탐지 통계, RAG 근거 검증 Q&A)
   * `utils/ui_theme.py` (다크/라이트 모드 및 Plotly 차트 테마 동기화 엔진)
   * `utils/sample_data.py` (외부 파일 없이 즉시 시연 가능한 내장 샘플 데이터셋)
4. **엔드포인트 유연성 설계:** 백엔드 API 서버 주소를 이미지 내부에 고정하지 않고 `BACKEND_URL` 환경변수로 동적 바인딩하여, 로컬 컨테이너 간 통신은 물론 외부 클라우드 API 서버와도 이미지 재빌드 없이 즉시 연결됩니다.

---

## 3. 이미지 빌드 및 `.tar` 아카이브 패키징 과정

소스코드 수정 및 기능 검증 완료 후, 로컬 Docker Engine에서 각 디렉터리의 `Dockerfile`을 기준으로 이미지를 빌드하고 이식용 `.tar` 파일로 추출했습니다.

```bash
# 1. 백엔드 Docker 이미지 빌드
docker build -t ai-integrated-backend:latest ./backend

# 2. 프론트엔드 Docker 이미지 빌드
docker build -t ai-integrated-frontend:latest ./frontend

# 3. 빌드 완료된 로컬 이미지 목록, 태그, 이미지 ID 및 용량 확인
docker images

# 4. 배포 및 제출용 단일 아카이브(.tar) 파일로 추출
docker save -o ai-integrated-backend.tar ai-integrated-backend:latest
docker save -o ai-integrated-frontend.tar ai-integrated-frontend:latest
```

---

## 4. 제출된 Docker 이미지(`.tar`) 로드·검증·실행 방법

평가 환경에서는 별도의 소스코드 빌드나 외부 레지스트리(`docker pull`) 없이 제공된 `.tar` 파일만으로 동일한 컨테이너를 즉시 기동할 수 있습니다.

### Step 1. `.tar` 아카이브에서 Docker 이미지 로드
```bash
docker load -i ai-integrated-backend.tar
docker load -i ai-integrated-frontend.tar
```

### Step 2. 로드된 이미지 정상 등록 및 메타데이터 검증
```bash
# 이미지 이름(REPOSITORY), 태그(TAG), 용량 확인
docker images

# 이미지 노출 포트, 환경변수, CMD 등 상세 설정 검증
docker inspect ai-integrated-backend:latest
docker inspect ai-integrated-frontend:latest
```

### Step 3. 로드된 이미지 기반 컨테이너 실행
```bash
# 1) 백엔드 컨테이너 실행 (Port 8000)
docker run -d \
  -p 8000:8000 \
  -e GEMINI_API_KEY="YOUR_GEMINI_API_KEY" \
  --name ai-backend \
  ai-integrated-backend:latest

# 2) 프론트엔드 컨테이너 실행 (Port 8501)
docker run -d \
  -p 8501:8501 \
  -e BACKEND_URL="[http://host.docker.internal:8000](http://host.docker.internal:8000)" \
  --name ai-frontend \
  ai-integrated-frontend:latest

# 3) 실행 중인 컨테이너 상태 및 포트 매핑 확인
docker ps
```

* **프론트엔드 대시보드 접속:** `http://localhost:8501`
* **백엔드 Swagger API 문서 확인:** `http://localhost:8000/docs`

---

## 5. 이미지 빌드 트러블슈팅 기록

* **발생 이슈:** 프론트엔드 최신 UI 변경 사항 반영을 위해 `docker build -t ai-integrated-frontend ./frontend` 재실행 중 `write /var/lib/desktop-containerd/daemon/io.containerd.metadata.v1.bolt/meta.db: read-only file system` 오류 발생.
* **원인 분석:** Windows WSL2 기반 Docker Desktop 가상 디스크가 절전 모드 전환 과정에서 파일시스템 보호를 위해 읽기 전용(`Read-Only`) 상태로 잠김.
* **해결 및 검증:** Docker Desktop을 완전히 종료한 뒤 터미널에서 `wsl --shutdown`을 실행해 WSL2 가상 머신을 초기화하고 Docker Desktop을 재기동했습니다. 이후 `ai-integrated-frontend:latest` 이미지를 정상 재빌드하고 `docker save`로 최신 `ai-integrated-frontend.tar` 아카이브까지 재생성을 완료했습니다.