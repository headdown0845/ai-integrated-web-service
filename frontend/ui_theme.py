import time
import requests
import streamlit as st


def inject_custom_css():
    st.markdown(
        """
        <style>
        /* 전체 상단 여백 및 폰트 정돈 */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }

        /* 히어로 배너 */
        .hero-banner {
            background: linear-gradient(135deg, #0F172A 0%, #1E293B 55%, #0C4A6E 100%);
            border: 1px solid rgba(56, 189, 248, 0.28);
            border-radius: 16px;
            padding: 2rem 2.2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(56, 189, 248, 0.15);
            color: #38BDF8;
            border: 1px solid rgba(56, 189, 248, 0.4);
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            margin-bottom: 0.75rem;
            letter-spacing: 0.03em;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            color: #F8FAFC;
            margin: 0 0 0.5rem 0;
            line-height: 1.25;
        }
        .hero-subtitle {
            font-size: 1rem;
            color: #94A3B8;
            margin: 0;
            line-height: 1.6;
        }

        /* KPI 상태 카드 */
        .kpi-card {
            background: #111827;
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 14px;
            padding: 1.2rem 1.3rem;
            height: 100%;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            border-color: rgba(56, 189, 248, 0.45);
        }
        .kpi-label {
            font-size: 0.82rem;
            color: #94A3B8;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.4rem;
        }
        .kpi-value {
            font-size: 1.45rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.25rem;
        }
        .kpi-sub {
            font-size: 0.8rem;
            color: #64748B;
        }

        /* 실시간 상태 점 애니메이션 */
        .status-dot-online {
            display: inline-block;
            width: 10px;
            height: 10px;
            background-color: #10B981;
            border-radius: 50%;
            margin-right: 6px;
            box-shadow: 0 0 8px #10B981;
        }
        .status-dot-offline {
            display: inline-block;
            width: 10px;
            height: 10px;
            background-color: #EF4444;
            border-radius: 50%;
            margin-right: 6px;
            box-shadow: 0 0 8px #EF4444;
        }

        /* 모듈 소개 카드 */
        .module-card {
            background: linear-gradient(180deg, #111827 0%, #0F172A 100%);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 14px;
            padding: 1.35rem;
            margin-bottom: 1rem;
            min-height: 185px;
            transition: all 0.2s ease;
        }
        .module-card:hover {
            border-color: #38BDF8;
            box-shadow: 0 8px 24px rgba(56, 189, 248, 0.12);
        }
        .module-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.6rem;
        }
        .module-num {
            font-size: 0.78rem;
            font-weight: 700;
            color: #38BDF8;
            background: rgba(56, 189, 248, 0.12);
            padding: 0.2rem 0.6rem;
            border-radius: 6px;
        }
        .module-title {
            font-size: 1.1rem;
            font-weight: 700;
            color: #F8FAFC;
            margin: 0.3rem 0 0.5rem 0;
        }
        .module-desc {
            font-size: 0.88rem;
            color: #94A3B8;
            line-height: 1.55;
            margin-bottom: 0.8rem;
        }
        .tech-tag {
            display: inline-block;
            font-size: 0.75rem;
            color: #CBD5E1;
            background: rgba(148, 163, 184, 0.14);
            padding: 0.18rem 0.55rem;
            border-radius: 5px;
            margin-right: 0.35rem;
            margin-bottom: 0.25rem;
        }

        /* 버튼 및 입력 위젯 라운딩 */
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def check_backend_health(backend_url: str) -> dict:
    """FastAPI 백엔드의 /openapi.json을 호출해 실시간 생존 여부, 응답 속도(ms), 등록된 API 경로 수를 측정합니다."""
    start = time.perf_counter()
    try:
        res = requests.get(f"{backend_url}/openapi.json", timeout=8)
        latency_ms = round((time.perf_counter() - start) * 1000)
        if res.status_code == 200:
            data = res.json()
            paths = data.get("paths", {})
            api_routes = [p for p in paths.keys() if p.startswith("/api")]
            return {
                "online": True,
                "latency_ms": latency_ms,
                "route_count": len(api_routes) if api_routes else len(paths),
                "version": data.get("info", {}).get("version", "1.0.0"),
            }
    except Exception:
        pass
    return {"online": False, "latency_ms": None, "route_count": 0, "version": "-"}


def render_sidebar_status(backend_url: str):
    """사이드바 상단에 브랜드 헤더와 실시간 서버 연결 배지를 표시합니다."""
    st.sidebar.markdown(
        """
        <div style="padding: 0.4rem 0 0.8rem 0;">
            <div style="font-size: 1.25rem; font-weight: 800; color: #F8FAFC;">⚡ AI Nexus Studio</div>
            <div style="font-size: 0.8rem; color: #94A3B8;">Enterprise AI & Data Platform</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if "server_health" not in st.session_state:
        st.session_state["server_health"] = check_backend_health(backend_url)

    health = st.session_state["server_health"]
    if health["online"]:
        st.sidebar.markdown(
            f"""
            <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.35);
                        border-radius: 10px; padding: 0.6rem 0.85rem; margin-bottom: 1rem; font-size: 0.82rem;">
                <span class="status-dot-online"></span>
                <strong style="color: #10B981;">Backend Online</strong>
                <span style="color: #94A3B8; float: right;">{health['latency_ms']} ms</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.sidebar.markdown(
            """
            <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.35);
                        border-radius: 10px; padding: 0.6rem 0.85rem; margin-bottom: 1rem; font-size: 0.82rem;">
                <span class="status-dot-offline"></span>
                <strong style="color: #EF4444;">Backend Offline</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_home_dashboard(backend_url: str):
    """메인 대시보드(Home) 화면을 렌더링합니다."""
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-badge">CLOUD NATIVE · FASTAPI + STREAMLIT ARCHITECTURE</div>
            <h1 class="hero-title">AI Nexus 통합 지능형 데이터 & 비전 플랫폼</h1>
            <p class="hero-subtitle">
                생성형 AI 자동화(Gemini), 정형 데이터 머신러닝 벤치마킹, 딥러닝 컴퓨터 비전(ResNet-18 · YOLOv8n),
                그리고 RAG 문서 질의응답 파이프라인을 단일 마이크로서비스 아키텍처로 통합했습니다.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_title, col_btn = st.columns([4, 1])
    with col_title:
        st.markdown("#### 📡 실시간 클라우드 인프라 모니터링")
    with col_btn:
        if st.button("🔄 서버 상태 재측정", use_container_width=True):
            st.session_state["server_health"] = check_backend_health(backend_url)
            st.rerun()

    health = st.session_state.get("server_health") or check_backend_health(backend_url)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        status_html = (
            '<span class="status-dot-online"></span><span style="color:#10B981;">Online</span>'
            if health["online"]
            else '<span class="status-dot-offline"></span><span style="color:#EF4444;">Offline</span>'
        )
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">API Server Status</div>
                <div class="kpi-value">{status_html}</div>
                <div class="kpi-sub">Hugging Face Cloud Runtime</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        latency_str = f"{health['latency_ms']} ms" if health["online"] else "N/A"
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Response Latency</div>
                <div class="kpi-value" style="color:#38BDF8;">{latency_str}</div>
                <div class="kpi-sub">OpenAPI Health Round-Trip</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Active Endpoints</div>
                <div class="kpi-value">{health['route_count']} Routes</div>
                <div class="kpi-sub">FastAPI RESTful Microservices</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            """
            <div class="kpi-card">
                <div class="kpi-label">AI Core Engines</div>
                <div class="kpi-value">5 Modules</div>
                <div class="kpi-sub">LLM · ML · CNN · YOLO · RAG</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### 🧩 탑재된 5대 핵심 AI 엔진 아키텍처")

    modules = [
        {
            "num": "MODULE 01",
            "title": "💬 Gemini 지능형 웹훅 자동 응대",
            "desc": "외부 채널에서 유입되는 고객 문의를 실시간으로 수신하고 문맥을 분석해 맞춤형 자동 답변을 생성합니다.",
            "tags": ["Gemini 3.5 Flash-Lite", "FastAPI Webhook", "Prompt Engineering"],
        },
        {
            "num": "MODULE 02",
            "title": "📊 PyData EDA & 6종 ML 모델 벤치마킹",
            "desc": "타이타닉·미국 신생아 데이터 탐색적 분석 및 6개 분류 모델의 4대 평가지표(Recall, F1, AUROC, PR-AUC)를 비교합니다.",
            "tags": ["XGBoost", "Random Forest", "Scikit-Learn", "Plotly"],
        },
        {
            "num": "MODULE 03",
            "title": "🔬 자동 객체 식별 & ResNet-18 정밀 분류",
            "desc": "이미지 내 주요 피사체를 자동 탐지·크롭한 뒤 사전학습된 ResNet-18 CNN으로 상위 확률 클래스를 인터랙티브 HUD로 시각화합니다.",
            "tags": ["PyTorch", "ResNet-18", "Interactive HUD"],
        },
        {
            "num": "MODULE 04",
            "title": "🎯 YOLOv8n 실시간 다중 객체 탐지",
            "desc": "고속 객체 탐지 모델 YOLOv8n으로 이미지 속 다중 객체의 바운딩 박스와 신뢰도 점수를 추출해 시각화합니다.",
            "tags": ["Ultralytics YOLOv8n", "Computer Vision", "Bounding Box"],
        },
        {
            "num": "MODULE 05",
            "title": "📚 LangChain + Gemini RAG 문서 Q&A",
            "desc": "업로드된 PDF 문서를 청킹·벡터 임베딩(FAISS)하여 환각 없이 문서 근거 기반의 정확한 질의응답을 수행합니다.",
            "tags": ["LangChain", "FAISS VectorDB", "gemini-embedding-001"],
        },
    ]

    row1 = st.columns(3)
    for idx in range(3):
        m = modules[idx]
        tags_html = "".join([f'<span class="tech-tag">{t}</span>' for t in m["tags"]])
        with row1[idx]:
            st.markdown(
                f"""
                <div class="module-card">
                    <div class="module-header"><span class="module-num">{m['num']}</span></div>
                    <div class="module-title">{m['title']}</div>
                    <div class="module-desc">{m['desc']}</div>
                    <div>{tags_html}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    row2 = st.columns(2)
    for idx in range(2):
        m = modules[idx + 3]
        tags_html = "".join([f'<span class="tech-tag">{t}</span>' for t in m["tags"]])
        with row2[idx]:
            st.markdown(
                f"""
                <div class="module-card">
                    <div class="module-header"><span class="module-num">{m['num']}</span></div>
                    <div class="module-title">{m['title']}</div>
                    <div class="module-desc">{m['desc']}</div>
                    <div>{tags_html}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.info(
        f"👈 **왼쪽 사이드바 메뉴**에서 원하는 모듈을 선택해 바로 실행해 보세요. "
        f"백엔드 API 명세서는 [{backend_url}/docs]({backend_url}/docs) 에서 실시간으로 확인할 수 있습니다."
    )