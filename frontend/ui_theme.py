import time
import requests
import streamlit as st


def inject_custom_css():
    theme_mode = st.session_state.get("ui_theme", "🌙 다크")
    is_dark = theme_mode == "🌙 다크"

    if is_dark:
        color_scheme = "dark"
        palette = {
            "app_bg": "#0B1120",
            "header_bg": "rgba(11, 17, 32, 0.88)",
            "sidebar_bg": "#111827",
            "sidebar_border": "rgba(148, 163, 184, 0.16)",
            "text_primary": "#F8FAFC",
            "text_secondary": "#94A3B8",
            "text_muted": "#64748B",
            "accent": "#38BDF8",
            "hero_bg": "linear-gradient(135deg, #0F172A 0%, #1E293B 55%, #0C4A6E 100%)",
            "hero_border": "rgba(56, 189, 248, 0.28)",
            "hero_shadow": "0 10px 30px rgba(0, 0, 0, 0.35)",
            "badge_bg": "rgba(56, 189, 248, 0.15)",
            "badge_border": "rgba(56, 189, 248, 0.4)",
            "card_bg": "#111827",
            "module_bg": "linear-gradient(180deg, #111827 0%, #0F172A 100%)",
            "card_border": "rgba(148, 163, 184, 0.18)",
            "card_shadow": "0 4px 16px rgba(0, 0, 0, 0.25)",
            "tag_bg": "rgba(148, 163, 184, 0.14)",
            "tag_text": "#CBD5E1",
            "tag_border": "transparent",
            "input_bg": "#1E293B",
            "input_border": "#334155",
        }
    else:
        color_scheme = "light"
        palette = {
            "app_bg": "#F1F5F9",
            "header_bg": "rgba(241, 245, 249, 0.92)",
            "sidebar_bg": "#FFFFFF",
            "sidebar_border": "#E2E8F0",
            "text_primary": "#0F172A",
            "text_secondary": "#475569",
            "text_muted": "#64748B",
            "accent": "#0284C7",
            "hero_bg": "linear-gradient(135deg, #FFFFFF 0%, #E0F2FE 55%, #BAE6FD 100%)",
            "hero_border": "rgba(2, 132, 199, 0.28)",
            "hero_shadow": "0 10px 25px rgba(15, 23, 42, 0.06)",
            "badge_bg": "rgba(2, 132, 199, 0.12)",
            "badge_border": "rgba(2, 132, 199, 0.35)",
            "card_bg": "#FFFFFF",
            "module_bg": "linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%)",
            "card_border": "#CBD5E1",
            "card_shadow": "0 4px 14px rgba(15, 23, 42, 0.05)",
            "tag_bg": "#E2E8F0",
            "tag_text": "#1E293B",
            "tag_border": "#CBD5E1",
            "input_bg": "#FFFFFF",
            "input_border": "#CBD5E1",
        }

    st.markdown(
        f"""
        <style>
        /* 루트 CSS 변수 및 컬러 스킴 강제 전환 */
        :root, .stApp, [data-testid="stAppViewContainer"] {{
            --background-color: {palette['app_bg']} !important;
            --secondary-background-color: {palette['sidebar_bg']} !important;
            --text-color: {palette['text_primary']} !important;
            --primary-color: {palette['accent']} !important;
            color-scheme: {color_scheme} !important;
        }}

        /* 최상위 및 메인 스크롤 배경 전체 적용 */
        html, body, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        section[data-testid="stMain"],
        [data-testid="stMainBlockContainer"] {{
            background-color: {palette['app_bg']} !important;
            color: {palette['text_primary']} !important;
        }}

        /* 상단 헤더 및 사이드바 배경 */
        [data-testid="stHeader"], header[data-testid="stHeader"] {{
            background-color: {palette['header_bg']} !important;
        }}
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div:first-child,
        [data-testid="stSidebarContent"] {{
            background-color: {palette['sidebar_bg']} !important;
            border-right: 1px solid {palette['sidebar_border']} !important;
        }}

        /* 텍스트 및 위젯 라벨 색상 */
        .stMarkdown, .stMarkdown p, .stMarkdown li,
        .stText, h1, h2, h3, h4, h5, h6, p, label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p,
        [data-testid="stMetricValue"],
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        button[data-baseweb="tab"] p {{
            color: {palette['text_primary']} !important;
        }}
        .stCaption, [data-testid="stCaptionContainer"] p {{
            color: {palette['text_secondary']} !important;
        }}

        /* 입력창, 셀렉트박스, 파일 업로더, 익스팬더, 보조 버튼 */
        input, textarea,
        [data-baseweb="select"] > div,
        [data-baseweb="base-input"],
        [data-baseweb="input"] {{
            background-color: {palette['input_bg']} !important;
            color: {palette['text_primary']} !important;
            border-color: {palette['input_border']} !important;
        }}
        [data-testid="stFileUploaderDropzone"] {{
            background-color: {palette['input_bg']} !important;
            border: 1px dashed {palette['input_border']} !important;
            color: {palette['text_primary']} !important;
        }}
        [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploaderDropzone"] small {{
            color: {palette['text_secondary']} !important;
        }}
        [data-testid="stExpander"] {{
            background-color: {palette['card_bg']} !important;
            border: 1px solid {palette['input_border']} !important;
            border-radius: 10px !important;
        }}
        .stButton > button[kind="secondary"],
        button[data-testid="stBaseButton-secondary"] {{
            background-color: {palette['card_bg']} !important;
            color: {palette['text_primary']} !important;
            border: 1px solid {palette['input_border']} !important;
        }}
        .stButton > button[kind="secondary"]:hover,
        button[data-testid="stBaseButton-secondary"]:hover {{
            border-color: {palette['accent']} !important;
            color: {palette['accent']} !important;
        }}

        /* 전체 상단 여백 및 폰트 정돈 */
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }}

        /* 사이드바 브랜드 헤더 */
        .sidebar-brand-title {{
            font-size: 1.25rem;
            font-weight: 800;
            color: {palette['text_primary']} !important;
        }}
        .sidebar-brand-sub {{
            font-size: 0.8rem;
            color: {palette['text_secondary']} !important;
        }}

        /* 히어로 배너 */
        .hero-banner {{
            background: {palette['hero_bg']};
            border: 1px solid {palette['hero_border']};
            border-radius: 16px;
            padding: 2rem 2.2rem;
            margin-bottom: 1.5rem;
            box-shadow: {palette['hero_shadow']};
        }}
        .hero-badge {{
            display: inline-block;
            background: {palette['badge_bg']};
            color: {palette['accent']} !important;
            border: 1px solid {palette['badge_border']};
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            margin-bottom: 0.75rem;
            letter-spacing: 0.03em;
        }}
        .hero-title {{
            font-size: 2rem;
            font-weight: 800;
            color: {palette['text_primary']} !important;
            margin: 0 0 0.5rem 0;
            line-height: 1.25;
        }}
        .hero-subtitle {{
            font-size: 1rem;
            color: {palette['text_secondary']} !important;
            margin: 0;
            line-height: 1.6;
        }}

        /* KPI 상태 카드 */
        .kpi-card {{
            background: {palette['card_bg']};
            border: 1px solid {palette['card_border']};
            box-shadow: {palette['card_shadow']};
            border-radius: 14px;
            padding: 1.2rem 1.3rem;
            height: 100%;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            border-color: {palette['accent']};
        }}
        .kpi-label {{
            font-size: 0.82rem;
            color: {palette['text_secondary']} !important;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.4rem;
        }}
        .kpi-value {{
            font-size: 1.45rem;
            font-weight: 700;
            color: {palette['text_primary']} !important;
            margin-bottom: 0.25rem;
        }}
        .kpi-accent {{
            color: {palette['accent']} !important;
        }}
        .kpi-sub {{
            font-size: 0.8rem;
            color: {palette['text_muted']} !important;
        }}

        /* 실시간 상태 점 */
        .status-dot-online {{
            display: inline-block;
            width: 10px;
            height: 10px;
            background-color: #10B981;
            border-radius: 50%;
            margin-right: 6px;
            box-shadow: 0 0 8px #10B981;
        }}
        .status-dot-offline {{
            display: inline-block;
            width: 10px;
            height: 10px;
            background-color: #EF4444;
            border-radius: 50%;
            margin-right: 6px;
            box-shadow: 0 0 8px #EF4444;
        }}

        /* 모듈 소개 카드 */
        .module-card {{
            background: {palette['module_bg']};
            border: 1px solid {palette['card_border']};
            box-shadow: {palette['card_shadow']};
            border-radius: 14px;
            padding: 1.35rem;
            margin-bottom: 1rem;
            min-height: 185px;
            transition: all 0.2s ease;
        }}
        .module-card:hover {{
            border-color: {palette['accent']};
            box-shadow: 0 8px 24px rgba(56, 189, 248, 0.14);
        }}
        .module-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.6rem;
        }}
        .module-num {{
            font-size: 0.78rem;
            font-weight: 700;
            color: {palette['accent']} !important;
            background: {palette['badge_bg']};
            padding: 0.2rem 0.6rem;
            border-radius: 6px;
        }}
        .module-title {{
            font-size: 1.1rem;
            font-weight: 700;
            color: {palette['text_primary']} !important;
            margin: 0.3rem 0 0.5rem 0;
        }}
        .module-desc {{
            font-size: 0.88rem;
            color: {palette['text_secondary']} !important;
            line-height: 1.55;
            margin-bottom: 0.8rem;
        }}
        .tech-tag {{
            display: inline-block;
            font-size: 0.75rem;
            color: {palette['tag_text']} !important;
            background: {palette['tag_bg']};
            border: 1px solid {palette['tag_border']};
            padding: 0.18rem 0.55rem;
            border-radius: 5px;
            margin-right: 0.35rem;
            margin-bottom: 0.25rem;
        }}

        /* 버튼 라운딩 */
        .stButton > button {{
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.2s ease;
        }}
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
    """사이드바 상단에 브랜드 헤더, 실시간 서버 연결 배지, 다크/라이트 테마 스위치를 표시합니다."""
    st.sidebar.markdown(
        """
        <div style="padding: 0.4rem 0 0.8rem 0;">
            <div class="sidebar-brand-title">⚡ AI Nexus Studio</div>
            <div class="sidebar-brand-sub">Enterprise AI & Data Platform</div>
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
                        border-radius: 10px; padding: 0.6rem 0.85rem; margin-bottom: 0.8rem; font-size: 0.82rem;">
                <span class="status-dot-online"></span>
                <strong style="color: #10B981;">Backend Online</strong>
                <span style="color: #64748B; float: right;">{health['latency_ms']} ms</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.sidebar.markdown(
            """
            <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.35);
                        border-radius: 10px; padding: 0.6rem 0.85rem; margin-bottom: 0.8rem; font-size: 0.82rem;">
                <span class="status-dot-offline"></span>
                <strong style="color: #EF4444;">Backend Offline</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.sidebar.radio(
        "🌓 화면 테마 설정",
        ["🌙 다크", "☀️ 라이트"],
        horizontal=True,
        key="ui_theme",
    )
    st.sidebar.divider()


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
                <div class="kpi-value kpi-accent">{latency_str}</div>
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