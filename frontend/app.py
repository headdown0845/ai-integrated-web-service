import base64
import json
import os
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from ui_theme import inject_custom_css, render_sidebar_status, render_home_dashboard

load_dotenv()

st.set_page_config(page_title="AI Nexus | 통합 AI·데이터 분석 플랫폼", page_icon="⚡", layout="wide")
inject_custom_css()

try:
    BACKEND_URL = st.secrets["BACKEND_URL"]
except Exception:
    BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
BACKEND_URL = BACKEND_URL.rstrip("/")

render_sidebar_status(BACKEND_URL)

menu = st.sidebar.radio(
    "실습 모듈 선택",
    [
        "🏠 통합 대시보드 (Home)",
        "1. Gemini 자동 답변 (Webhook)",
        "2. 데이터 분석 & Titanic ML",
        "3. CNN 자동 객체 식별 & 분류",
        "4. YOLO 다중 객체 탐지",
        "5. RAG 문서 Q&A (LangChain)",
    ],
)


def render_hover_object_hud(image_bytes: bytes, mime_type: str, width: int, height: int, regions: list, mode: str = "cnn"):
    b64_img = base64.b64encode(image_bytes).decode("utf-8")
    regions_json = json.dumps(regions, ensure_ascii=False)
    aspect_height = max(420, min(700, int(680 * (height / max(width, 1))) + 70))

    html_code = f"""
    <div style="font-family: 'Segoe UI', sans-serif; color: #fff; background: #0f172a; padding: 12px; border-radius: 10px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; font-size:13px;">
            <span>✨ <b>자동 식별된 객체({len(regions)}개) 위에 마우스를 올려보세요</b> (호버 시 바운딩 박스 및 상세 확률 표시)</span>
            <label style="cursor:pointer; color:#94a3b8;">
                <input type="checkbox" id="peekBoxes" onchange="togglePeek(this.checked)"> 탐지 위치 미리보기
            </label>
        </div>

        <div id="hud-container" style="position: relative; width: 100%; max-width: 780px; margin: 0 auto; border: 1px solid #334155; border-radius: 6px; overflow: hidden;">
            <img src="data:{mime_type};base64,{b64_img}" style="width: 100%; display: block;" />
            <svg id="hud-svg" viewBox="0 0 {width} {height}" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%;"></svg>

            <div id="hud-tooltip" style="
                display: none;
                position: fixed;
                z-index: 9999;
                background: rgba(15, 23, 42, 0.95);
                border: 1.5px solid #22d3ee;
                box-shadow: 0 4px 20px rgba(6, 182, 212, 0.5);
                border-radius: 8px;
                padding: 10px 14px;
                min-width: 230px;
                pointer-events: none;
                font-size: 12px;
                line-height: 1.5;
            "></div>
        </div>
    </div>

    <script>
        const regions = {regions_json};
        const mode = "{mode}";
        const svg = document.getElementById('hud-svg');
        const tooltip = document.getElementById('hud-tooltip');
        let peekMode = false;

        function renderBoxes() {{
            svg.innerHTML = '';
            regions.forEach((reg) => {{
                const [x1, y1, x2, y2] = reg.bbox;
                const boxW = x2 - x1;
                const boxH = y2 - y1;

                const group = document.createElementNS('http://www.w3.org/2000/svg', 'g');
                group.style.cursor = 'pointer';

                const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
                rect.setAttribute('x', x1);
                rect.setAttribute('y', y1);
                rect.setAttribute('width', boxW);
                rect.setAttribute('height', boxH);
                rect.setAttribute('fill', 'rgba(0, 0, 0, 0)');
                rect.setAttribute('stroke', peekMode ? 'rgba(34, 211, 238, 0.45)' : 'transparent');
                rect.setAttribute('stroke-width', peekMode ? '2' : '0');
                if (peekMode) rect.setAttribute('stroke-dasharray', '6,4');

                const badgeGroup = document.createElementNS('http://www.w3.org/2000/svg', 'g');
                badgeGroup.style.display = 'none';

                const labelText = mode === 'cnn'
                    ? `${{reg.predicted_class}} (${{reg.confidence}}%)`
                    : `${{reg.label}} (${{reg.confidence}}%)`;

                const badgeW = Math.max(110, labelText.length * 8.5);
                const badgeH = 24;
                const badgeY = Math.max(0, y1 - badgeH);

                const badgeBg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
                badgeBg.setAttribute('x', x1);
                badgeBg.setAttribute('y', badgeY);
                badgeBg.setAttribute('width', badgeW);
                badgeBg.setAttribute('height', badgeH);
                badgeBg.setAttribute('fill', '#06b6d4');

                const badgeTxt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
                badgeTxt.setAttribute('x', x1 + 6);
                badgeTxt.setAttribute('y', badgeY + 16);
                badgeTxt.setAttribute('fill', '#0f172a');
                badgeTxt.setAttribute('font-size', '13');
                badgeTxt.setAttribute('font-weight', 'bold');
                badgeTxt.textContent = labelText;

                badgeGroup.appendChild(badgeBg);
                badgeGroup.appendChild(badgeTxt);

                group.appendChild(rect);
                group.appendChild(badgeGroup);

                group.addEventListener('mouseenter', () => {{
                    rect.setAttribute('fill', 'rgba(34, 211, 238, 0.14)');
                    rect.setAttribute('stroke', '#22d3ee');
                    rect.setAttribute('stroke-width', '3.5');
                    rect.removeAttribute('stroke-dasharray');
                    badgeGroup.style.display = 'block';

                    if (mode === 'cnn') {{
                        const top3Html = reg.top3.map((item, idx) =>
                            `<div style="display:flex; justify-content:space-between; color:${{idx===0 ? '#67e8f9' : '#cbd5e1'}};">
                                <span>${{idx+1}}. ${{item.class}}</span>
                                <b>${{item.prob}}%</b>
                            </div>`
                        ).join('');

                        tooltip.innerHTML = `
                            <div style="color:#22d3ee; font-weight:bold; border-bottom:1px solid #334155; padding-bottom:4px; margin-bottom:6px;">
                                [${{reg.id}}] 자동 탐지 객체 · ${{reg.animal_type}}
                            </div>
                            <div style="font-size:14px; font-weight:bold; color:#fff; margin-bottom:4px;">
                                ${{reg.predicted_class}} <span style="color:#34d399;">(${{reg.confidence}}%)</span>
                            </div>
                            <div style="margin-bottom:6px;">${{top3Html}}</div>
                            <div style="color:#94a3b8; font-size:11px; border-top:1px solid #334155; padding-top:4px;">
                                영역 좌표: (${{x1}}, ${{y1}}) ~ (${{x2}}, ${{y2}}) · ${{boxW}}×${{boxH}}px
                            </div>
                        `;
                    }} else {{
                        tooltip.innerHTML = `
                            <div style="color:#22d3ee; font-weight:bold; border-bottom:1px solid #334155; padding-bottom:4px; margin-bottom:6px;">
                                [${{reg.id}}] YOLOv8n 탐지 객체
                            </div>
                            <div style="font-size:15px; font-weight:bold; color:#fff; margin-bottom:6px;">
                                ${{reg.label}} <span style="color:#34d399;">(${{reg.confidence}}%)</span>
                            </div>
                            <div style="color:#94a3b8; font-size:11px; border-top:1px solid #334155; padding-top:4px;">
                                바운딩 박스: (${{x1}}, ${{y1}}) ~ (${{x2}}, ${{y2}})<br/>
                                객체 크기: ${{boxW}} × ${{boxH}} px
                            </div>
                        `;
                    }}
                    tooltip.style.display = 'block';
                }});

                group.addEventListener('mousemove', (e) => {{
                    let left = e.clientX + 16;
                    let top = e.clientY + 16;
                    if (left + 250 > window.innerWidth) left = e.clientX - 245;
                    if (top + 170 > window.innerHeight) top = e.clientY - 165;
                    tooltip.style.left = left + 'px';
                    tooltip.style.top = top + 'px';
                }});

                group.addEventListener('mouseleave', () => {{
                    rect.setAttribute('fill', 'rgba(0, 0, 0, 0)');
                    rect.setAttribute('stroke', peekMode ? 'rgba(34, 211, 238, 0.45)' : 'transparent');
                    rect.setAttribute('stroke-width', peekMode ? '2' : '0');
                    if (peekMode) rect.setAttribute('stroke-dasharray', '6,4');
                    badgeGroup.style.display = 'none';
                    tooltip.style.display = 'none';
                }});

                svg.appendChild(group);
            }});
        }}

        function togglePeek(checked) {{
            peekMode = checked;
            renderBoxes();
        }}

        renderBoxes();
    </script>
    """
    components.html(html_code, height=aspect_height)


if menu == "🏠 통합 대시보드 (Home)":
    render_home_dashboard(BACKEND_URL)

elif menu.startswith("1."):
    st.header("🤖 1. Gemini 자동 답변 웹훅(Webhook)")
    st.caption("외부 웹훅 요청(POST /api/webhook/reply)을 시뮬레이션하여 Gemini가 자동으로 응대 답변을 생성합니다.")

    col1, col2 = st.columns(2)
    with col1:
        author = st.text_input("작성자 이름", "김철수")
    with col2:
        channel = st.selectbox("유입 채널", ["웹 문의", "블로그 댓글", "스마트스토어 Q&A", "고객센터"])

    content = st.text_area("고객 문의 / 댓글 내용", "안녕하세요! 어제 주문한 상품은 언제쯤 발송될까요?")

    if st.button("웹훅 전송 및 AI 답변 생성", type="primary"):
        with st.spinner("Gemini가 답변을 작성하고 있습니다..."):
            res = requests.post(
                f"{BACKEND_URL}/api/webhook/reply",
                json={"author": author, "channel": channel, "content": content},
            )
        if res.status_code == 200:
            data = res.json()
            st.success("자동 답변 생성 완료!")
            st.markdown("### 💬 AI 생성 답변")
            st.info(data["ai_reply"])
            with st.expander("원본 Webhook JSON 응답 보기"):
                st.json(data)
        else:
            st.error(f"오류 발생: {res.text}")

elif menu.startswith("2."):
    st.header("📊 2. PyData EDA(2종) & Titanic 6개 모델 성능 비교")
    tab1, tab2 = st.tabs(["📈 데이터셋 2종 EDA", "🤖 Titanic 6개 모델 벤치마크"])

    with tab1:
        if st.button("PyData 데이터셋 2종 분석 실행", type="primary"):
            with st.spinner("Titanic & USA Baby Names 데이터를 분석 중입니다..."):
                res = requests.get(f"{BACKEND_URL}/api/ml/eda")
            if res.status_code == 200:
                data = res.json()

                st.subheader("1) Titanic 데이터셋 EDA")
                t = data["titanic"]
                c1, c2, c3 = st.columns(3)
                c1.metric("전체 승객 수", f"{t['rows']}명")
                c2.metric("평균 연령", f"{t['age_stats']['mean']}세")
                c3.metric("중앙 연령", f"{t['age_stats']['median']}세")

                col_a, col_b = st.columns(2)
                with col_a:
                    st.write("**성별 생존율**")
                    st.bar_chart(pd.Series(t["survival_by_sex"]))
                with col_b:
                    st.write("**객실 등급별 생존율**")
                    st.bar_chart(pd.Series(t["survival_by_pclass"]))

                st.divider()
                st.subheader("2) USA Baby Names (2010) 데이터셋 EDA")
                b = data["babynames"]
                c1, c2 = st.columns(2)
                c1.metric("등록된 고유 이름 수", f"{b['total_names']:,}개")
                c2.metric("총 출생아 수", f"{b['total_births']:,}명")

                col_c, col_d = st.columns(2)
                with col_c:
                    st.write("**여자아이 인기 이름 Top 10**")
                    df_f = pd.DataFrame(b["top10_female"]).set_index("name")
                    st.bar_chart(df_f)
                with col_d:
                    st.write("**남자아이 인기 이름 Top 10**")
                    df_m = pd.DataFrame(b["top10_male"]).set_index("name")
                    st.bar_chart(df_m)
            else:
                st.error(f"오류 발생: {res.text}")

    with tab2:
        st.caption("train.csv로 6개 모델을 학습하고, test.csv 예측 결과를 genderclassmodel.csv 정답과 비교합니다.")
        if st.button("6개 머신러닝 모델 학습 및 평가 실행", type="primary"):
            with st.spinner("6개 모델 학습 및 평가 중입니다 (약 5초 소요)..."):
                res = requests.get(f"{BACKEND_URL}/api/ml/titanic")
            if res.status_code == 200:
                data = res.json()
                df = pd.DataFrame(data["comparison"])
                best = data["best_model"]

                st.success(
                    f"🏆 최종 선정 모델: **{best['model']}** "
                    f"(F1-score: {best['f1_score']}, PR-AUC: {best['prauc']}, AUROC: {best['auroc']}, Recall: {best['recall']})"
                )
                st.subheader("모델별 4대 평가지표 비교표")
                st.dataframe(df, use_container_width=True)

                st.subheader("모델별 지표 비교 차트")
                st.bar_chart(df.set_index("model"))
            else:
                st.error(f"오류 발생: {res.text}")

elif menu.startswith("3."):
    st.header("🐕🐈 3. 자동 객체 식별 & ResNet-18 정밀 분류")
    st.caption("이미지를 첨부하면 객체 위치를 자동으로 식별하고, 마우스를 올린 객체만 바운딩 박스와 세부 확률이 표시됩니다.")

    uploaded = st.file_uploader("이미지 파일을 업로드하세요 (JPG, PNG)", type=["jpg", "jpeg", "png"])
    if uploaded:
        if st.button("자동 객체 식별 및 분류 실행", type="primary"):
            with st.spinner("객체 위치를 자동 탐지하고 ResNet-18로 분석 중입니다..."):
                res = requests.post(
                    f"{BACKEND_URL}/api/vision/cnn",
                    files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                )
            if res.status_code == 200:
                data = res.json()
                col_left, col_right = st.columns([1.6, 1])
                with col_left:
                    render_hover_object_hud(
                        uploaded.getvalue(), uploaded.type, data["width"], data["height"], data["regions"], mode="cnn"
                    )
                with col_right:
                    st.success(f"자동 식별된 객체: **총 {data['detected_count']}개** ({data['animal_type']})")
                    st.metric("전체 이미지 대표 클래스", data["predicted_class"], f"신뢰도 {data['confidence']}%")
                    st.write("**전체 이미지 Top-3 확률**")
                    st.dataframe(pd.DataFrame(data["top3"]), use_container_width=True)
            else:
                st.error(f"오류 발생: {res.text}")

elif menu.startswith("4."):
    st.header("🎯 4. YOLOv8n 다중 객체 탐지 (Interactive HUD)")
    st.caption("여러 사물이나 차량, 사람이 포함된 사진을 업로드하면 자동으로 객체를 탐지합니다.")

    conf_threshold = st.slider("탐지 신뢰도 임계값 (Confidence)", 0.10, 0.90, 0.25, 0.05)
    uploaded_yolo = st.file_uploader("다중 객체 이미지를 업로드하세요 (JPG, PNG)", type=["jpg", "jpeg", "png"], key="yolo_up")

    if uploaded_yolo:
        if st.button("YOLO 객체 탐지 실행", type="primary"):
            with st.spinner("YOLOv8n 모델이 객체를 탐지 중입니다..."):
                res = requests.post(
                    f"{BACKEND_URL}/api/vision/yolo",
                    files={"file": (uploaded_yolo.name, uploaded_yolo.getvalue(), uploaded_yolo.type)},
                    data={"conf": conf_threshold},
                )
            if res.status_code == 200:
                data = res.json()
                col_left, col_right = st.columns([1.6, 1])
                with col_left:
                    render_hover_object_hud(
                        uploaded_yolo.getvalue(), uploaded_yolo.type, data["width"], data["height"], data["detections"], mode="yolo"
                    )
                with col_right:
                    st.success(f"탐지된 객체 수: **총 {data['count']}개**")
                    if data["detections"]:
                        df_det = pd.DataFrame(data["detections"])[["id", "label", "confidence", "bbox"]]
                        df_det.columns = ["ID", "객체 클래스", "신뢰도(%)", "좌표(x1,y1,x2,y2)"]
                        st.dataframe(df_det, use_container_width=True)
                    else:
                        st.warning("설정된 신뢰도 이상으로 탐지된 객체가 없습니다. 임계값을 낮춰보세요.")
            else:
                st.error(f"오류 발생: {res.text}")

elif menu.startswith("5."):
    st.header("📄 5. LangChain + Gemini RAG 문서 Q&A")
    st.caption("PDF 또는 TXT 문서를 벡터 DB(FAISS)에 인덱싱한 뒤, 문서 내용을 근거로 질의응답을 수행합니다.")

    st.subheader("Step 1. 문서 업로드 및 벡터 DB 인덱싱")
    doc_file = st.file_uploader("PDF 또는 TXT 파일을 선택하세요", type=["pdf", "txt"])

    if doc_file:
        if st.button("문서 벡터 DB 인덱싱 실행", type="primary"):
            with st.spinner("문서를 분할하고 Gemini 임베딩 벡터를 생성 중입니다..."):
                res = requests.post(
                    f"{BACKEND_URL}/api/rag/upload",
                    files={"file": (doc_file.name, doc_file.getvalue(), doc_file.type)},
                )
            if res.status_code == 200:
                info = res.json()
                st.session_state["indexed_doc"] = info
                st.success(
                    f"✅ 인덱싱 완료! 파일: **{info['filename']}** "
                    f"(총 {info['page_count']}페이지 / {info['chunk_count']}개 청크 생성)"
                )
            else:
                st.error(f"인덱싱 오류: {res.text}")

    if "indexed_doc" in st.session_state:
        st.info(f"현재 로드된 문서: **{st.session_state['indexed_doc']['filename']}**")

    st.divider()
    st.subheader("Step 2. 문서 기반 질문하기")
    question = st.text_input("업로드한 문서 내용에 대해 질문하세요", placeholder="예: 이 문서의 핵심 요약과 주요 일정을 알려줘")

    if st.button("AI에게 질문하기", type="primary") and question:
        with st.spinner("벡터 DB에서 관련 내용을 검색하고 Gemini가 답변을 작성 중입니다..."):
            res = requests.post(
                f"{BACKEND_URL}/api/rag/ask",
                json={"question": question},
            )
        if res.status_code == 200:
            ans_data = res.json()
            st.markdown("### 💡 AI 답변")
            st.write(ans_data["answer"])

            if ans_data.get("sources"):
                with st.expander("🔍 답변 근거로 사용된 문서 청크 보기"):
                    for i, src in enumerate(ans_data["sources"], 1):
                        st.markdown(f"**[근거 {i}] 출처: {src['source']}**")
                        st.caption(src["content"])
                        st.divider()
        else:
            st.error(f"질의응답 오류: {res.text}")