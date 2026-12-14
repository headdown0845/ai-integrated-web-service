import ast
import time
import pandas as pd
import requests
import streamlit as st

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False


def _extract_clean_text(raw_content) -> str:
    if isinstance(raw_content, list):
        texts = [
            item.get("text", "")
            for item in raw_content
            if isinstance(item, dict) and item.get("type") == "text"
        ]
        return "\n".join(texts).strip() if texts else str(raw_content)
    if isinstance(raw_content, dict):
        return str(raw_content.get("text", raw_content)).strip()

    text_str = str(raw_content).strip()
    if text_str.startswith("[") and "'text'" in text_str:
        try:
            parsed = ast.literal_eval(text_str)
            if isinstance(parsed, list):
                texts = [
                    item.get("text", "")
                    for item in parsed
                    if isinstance(item, dict) and "text" in item
                ]
                if texts:
                    return "\n".join(texts).strip()
        except Exception:
            pass
    return text_str.replace("\\n", "\n").strip()


def render_yolo_analytics(data: dict, backend_url: str, result_key: str):
    """YOLOv8n 탐지 결과에 대한 요약 KPI, 통계 차트 2종, Gemini 장면 분석 브리핑을 렌더링합니다."""
    detections = data.get("detections", [])
    if not detections:
        return

    df = pd.DataFrame(detections).copy()
    df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce").fillna(0.0)

    total_count = len(df)
    unique_classes = df["label"].nunique()
    avg_conf = round(float(df["confidence"].mean()), 1)
    top_idx = df["confidence"].idxmax()
    top_label = df.loc[top_idx, "label"]
    top_conf = round(float(df.loc[top_idx, "confidence"]), 1)

    st.divider()
    st.subheader("📈 YOLOv8n 탐지 객체 통계 대시보드")

    # 1. 상단 4대 핵심 KPI 지표
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("총 탐지 객체 수", f"{total_count}개")
    m2.metric("탐지된 클래스 종류", f"{unique_classes}종")
    m3.metric("평균 탐지 신뢰도", f"{avg_conf}%")
    m4.metric("최고 신뢰도 객체", f"{top_label}", f"{top_conf}%")

    # 현재 테마에 맞춘 차트 색상 설정
    is_dark = st.session_state.get("ui_theme", "🌙 다크") == "🌙 다크"
    font_color = "#F8FAFC" if is_dark else "#0F172A"
    grid_color = "rgba(148, 163, 184, 0.2)" if is_dark else "rgba(100, 116, 139, 0.2)"

    class_counts = df["label"].value_counts()

    col_chart1, col_chart2 = st.columns(2, gap="large")

    with col_chart1:
        st.markdown("**🍩 클래스별 탐지 객체 비율**")
        if HAS_PLOTLY:
            fig_pie = go.Figure(
                data=[
                    go.Pie(
                        labels=class_counts.index.tolist(),
                        values=class_counts.values.tolist(),
                        hole=0.48,
                        textinfo="label+value+percent",
                        textfont=dict(color=font_color, size=12),
                        marker=dict(
                            colors=["#38BDF8", "#10B981", "#F59E0B", "#818CF8", "#F472B6", "#2DD4BF"]
                        ),
                    )
                ]
            )
            fig_pie.update_layout(
                height=340,
                margin=dict(t=20, b=20, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=font_color),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5),
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.bar_chart(class_counts)

    with col_chart2:
        st.markdown("**📊 객체별 탐지 신뢰도(Confidence %) 비교**")
        df_sorted = df.sort_values("confidence", ascending=True).copy()
        df_sorted["display_name"] = df_sorted.apply(
            lambda r: f"[{r['id']}] {r['label']}", axis=1
        )

        if HAS_PLOTLY:
            fig_bar = go.Figure(
                data=[
                    go.Bar(
                        x=df_sorted["confidence"].tolist(),
                        y=df_sorted["display_name"].tolist(),
                        orientation="h",
                        text=[f"{c:.1f}%" for c in df_sorted["confidence"]],
                        textposition="outside",
                        textfont=dict(color=font_color, size=12),
                        marker=dict(
                            color=df_sorted["confidence"].tolist(),
                            colorscale="Tealgrn",
                            cmin=0,
                            cmax=100,
                        ),
                    )
                ]
            )
            fig_bar.add_vline(
                x=avg_conf,
                line_dash="dash",
                line_color="#F59E0B",
                annotation_text=f"평균 {avg_conf}%",
                annotation_position="top right",
                annotation_font_color="#F59E0B",
            )
            fig_bar.update_layout(
                height=340,
                margin=dict(t=25, b=20, l=10, r=35),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=font_color),
                xaxis=dict(range=[0, 112], gridcolor=grid_color, title="신뢰도 (%)"),
                yaxis=dict(gridcolor=grid_color),
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.bar_chart(df_sorted.set_index("display_name")["confidence"])

    # 2. Gemini AI 장면 분석 브리핑
    brief_state_key = f"yolo_brief_{result_key}"
    if st.button("🤖 Gemini AI 비전 장면 분석 브리핑 생성", type="primary", use_container_width=True):
        summary_items = [f"{k} {v}개" for k, v in class_counts.items()]
        prompt_text = (
            f"컴퓨터 비전(YOLOv8n) 객체 탐지 결과를 분석해 이 이미지가 어떤 장면인지 3~4줄로 요약 브리핑해 주세요. "
            f"탐지된 객체 구성: {', '.join(summary_items)} (총 {total_count}개, 평균 신뢰도 {avg_conf}%, "
            f"최고 신뢰도 객체는 {top_label} {top_conf}%)."
        )
        t0 = time.perf_counter()
        with st.spinner("Gemini가 탐지된 객체 분포를 바탕으로 이미지 상황을 분석 중입니다..."):
            try:
                res = requests.post(
                    f"{backend_url}/api/webhook/reply",
                    json={
                        "author": "YOLOv8n 비전 엔진",
                        "channel": "객체 탐지 리포트",
                        "content": prompt_text,
                    },
                    timeout=15,
                )
                elapsed = round(time.perf_counter() - t0, 2)
                if res.status_code == 200:
                    reply = _extract_clean_text(res.json().get("ai_reply", ""))
                    st.session_state[brief_state_key] = (reply, elapsed)
                else:
                    st.session_state[brief_state_key] = (
                        f"이미지 내에서 총 {total_count}개의 객체({', '.join(summary_items)})가 평균 {avg_conf}% 신뢰도로 탐지되었습니다.",
                        elapsed,
                    )
            except Exception:
                st.session_state[brief_state_key] = (
                    f"총 {total_count}개의 객체({', '.join(summary_items)})가 식별되었으며, '{top_label}' 객체가 {top_conf}%로 가장 높은 정확도를 보였습니다.",
                    0.0,
                )

    if brief_state_key in st.session_state:
        brief_text, brief_sec = st.session_state[brief_state_key]
        st.info(f"**💡 AI 비전 장면 브리핑** (⏱️ {brief_sec}초)\n\n{brief_text}")