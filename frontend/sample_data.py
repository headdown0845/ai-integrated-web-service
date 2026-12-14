import io
import requests
import streamlit as st
from PIL import Image, ImageDraw

WEBHOOK_SAMPLES = [
    {
        "label": "📦 배송 일정 문의",
        "author": "박지민",
        "channel": "스마트스토어 Q&A",
        "content": "안녕하세요! 어제 오후 2시쯤 주문 결제를 마쳤는데, 오늘 출고되어 내일 받아볼 수 있을까요? 주말 행사에 꼭 필요해서 확인 부탁드립니다.",
    },
    {
        "label": "💳 교환/반품 접수",
        "author": "이서연",
        "channel": "고객센터",
        "content": "방금 배송받은 상품의 사이즈가 생각보다 작아서 한 치수 큰 제품으로 교환하고 싶습니다. 교환 절차와 왕복 배송비가 어떻게 되는지 알려주세요.",
    },
    {
        "label": "🤝 B2B 솔루션 도입 문의",
        "author": "최현우 팀장",
        "channel": "웹 문의",
        "content": "저희 쇼핑몰 고객센터에 귀사의 AI 자동 응대 웹훅 솔루션을 연동하고 싶습니다. 월 5만 건 기준 API 처리 속도와 도입 절차를 안내받을 수 있을까요?",
    },
]

IMAGE_SOURCES = {
    "dog": {
        "label": "🐕 샘플 1: 강아지 (PyTorch 공식 예제)",
        "filename": "sample_dog.jpg",
        "url": "https://raw.githubusercontent.com/pytorch/hub/master/images/dog.jpg",
    },
    "cat": {
        "label": "🐈 샘플 2: 고양이 (PyTorch 공식 예제)",
        "filename": "sample_cat.jpg",
        "url": "https://raw.githubusercontent.com/pytorch/serve/master/docs/images/kitten_small.jpg",
    },
    "street": {
        "label": "🚌 샘플 1: 도심 거리 & 버스 (다중 객체)",
        "filename": "sample_street_bus.jpg",
        "url": "https://raw.githubusercontent.com/ultralytics/yolov5/master/data/images/bus.jpg",
    },
    "sports": {
        "label": "⚽ 샘플 2: 인물 & 스포츠 (다중 객체)",
        "filename": "sample_sports.jpg",
        "url": "https://raw.githubusercontent.com/ultralytics/yolov5/master/data/images/zidane.jpg",
    },
}
RAG_SAMPLES = [
    {
        "label": "📘 샘플 문서 1: AI Nexus 플랫폼 기술 백서",
        "filename": "AI_Nexus_기술백서_2026.txt",
        "content": """[AI Nexus 통합 지능형 데이터 & 비전 플랫폼 기술 백서 - 2026]

1. 시스템 아키텍처 개요
AI Nexus는 FastAPI 기반의 비동기 백엔드 마이크로서비스와 Streamlit 기반의 인터랙티브 프론트엔드로 구성된 클라우드 네이티브 AI 플랫폼이다. 백엔드는 Hugging Face Spaces(16GB RAM) 환경에 배포되며, 프론트엔드는 Streamlit Community Cloud와 REST API로 통신한다.

2. 핵심 AI 엔진 구성
- 생성형 AI 자동 응대 모듈: Google Gemini(gemini-3.5-flash-lite) 모델을 활용하여 외부 웹훅으로 유입되는 고객 문의를 채널별 톤앤매너에 맞춰 1.5초 이내에 자동 응답한다.
- 정형 데이터 머신러닝 모듈: Titanic 승객 데이터를 기반으로 KNN, Logistic Regression, Naive Bayes, Decision Tree, Random Forest, XGBoost 등 6개 분류 모델을 학습시키고 Recall, F1-score, AUROC, PR-AUC 4대 평가지표로 성능을 검증한다.
- 컴퓨터 비전 모듈: ResNet-18 기반 이미지 정밀 분류 파이프라인과 Ultralytics YOLOv8n 기반 실시간 다중 객체 탐지 모델을 탑재하고 있으며, 웹 브라우저 상에서 마우스 오버 시 바운딩 박스와 신뢰도를 표시하는 인터랙티브 HUD를 제공한다.
- RAG 문서 질의응답 모듈: LangChain 프레임워크와 FAISS 인메모리 벡터 데이터베이스, 그리고 gemini-embedding-001 임베딩 모델을 결합하여 업로드된 PDF 및 TXT 문서의 청크를 검색하고 출처 기반의 정확한 답변을 생성한다.

3. 보안 및 운영 정책
모든 외부 API 인증 키(GEMINI_API_KEY)는 코드 저장소에 포함하지 않고 클라우드 플랫폼의 암호화된 Secrets 환경 변수로 분리 관리한다.
""",
        "questions": [
            "이 플랫폼에 탑재된 5가지 핵심 기능을 요약해줘.",
            "RAG 모듈에서는 어떤 임베딩 모델과 벡터 DB를 사용하나요?",
            "보안 및 API 키 관리는 어떤 방식으로 처리되나요?",
        ],
    },
    {
        "label": "📋 샘플 문서 2: 사내 원격근무 및 정보보안 규정",
        "filename": "사내_원격근무_보안가이드_2026.txt",
        "content": """[2026년 사내 하이브리드 원격근무 및 정보보안 운영 지침]

제1조 (원격근무 운영 기준)
전 임직원은 부서장 승인 하에 주 2회까지 자택 또는 지정된 스마트오피스에서 원격근무를 시행할 수 있다. 원격근무일에도 코어타임(오전 10시 ~ 오후 4시) 동안은 사내 메신저와 화상회의 시스템에 즉시 응답 가능한 상태를 유지해야 한다.

제2조 (네트워크 및 단말기 보안)
원격근무 시 반드시 회사에서 지급한 보안 노트북과 사내 전용 VPN(WireGuard)을 통해서만 내부 개발 서버 및 데이터베이스에 접속해야 한다. 카페, 공항 등 개방형 공용 Wi-Fi를 이용한 업무 시스템 접속은 엄격히 금지된다.

제3조 (생성형 AI 및 소스코드 반출 금지)
고객 개인정보, 미공개 재무 데이터, 상용 서비스의 API 키 및 비밀번호는 외부 생성형 AI 프롬프트에 입력하거나 개인 클라우드에 업로드할 수 없다. 위반 시 정보보안위원회 심의를 거쳐 징계 조치가 이루어질 수 있다.

제4조 (원격근무 장비 지원)
연속 6개월 이상 재직한 정규직 직원에게는 재택근무 환경 구축을 위해 연 1회 최대 30만 원 한도 내에서 모니터, 키보드, 웹캠 구입 비용을 실비 지원한다.
""",
        "questions": [
            "원격근무는 주 몇 회까지 가능하고 코어타임은 몇 시인가요?",
            "공용 Wi-Fi 사용 규정과 VPN 접속 규칙을 알려줘.",
            "재택근무 장비 구입 지원금 한도와 대상 조건은 무엇인가요?",
        ],
    },
]


@st.cache_data(show_spinner=False)
@st.cache_data(show_spinner=False)
def _download_image_bytes(url: str, fallback_key: str) -> bytes:
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code == 200 and len(res.content) > 1000:
            return res.content
    except Exception:
        pass

    img = Image.new("RGB", (640, 420), color=(30, 41, 59))
    draw = ImageDraw.Draw(img)
    draw.rectangle([160, 100, 480, 320], outline=(56, 189, 248), width=5)
    draw.text((220, 200), f"Sample: {fallback_key.upper()}", fill=(248, 250, 252))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def get_sample_image(key: str) -> tuple[str, bytes, str]:
    info = IMAGE_SOURCES[key]
    img_bytes = _download_image_bytes(info["url"], key)
    return info["filename"], img_bytes, "image/jpeg"