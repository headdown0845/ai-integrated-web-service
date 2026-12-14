import ast
import io
import time
from typing import Optional
import pandas as pd
import requests
import streamlit as st

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False


def _get_prob(item: dict) -> float:
    """top3 딕셔너리 키 이름(prob, probability, confidence 등)에 관계없이 확률 값을 추출합니다."""
    if not isinstance(item, dict):
        return 0.0
    for key in ("prob", "probability", "confidence", "score", "percent"):
        if key in item and item[key] is not None:
            try:
                return float(item[key])
            except (ValueError, TypeError):
                pass
    for val in item.values():
        if isinstance(val, (int, float)):
            return float(val)
    return 0.0


def _get_label(item: dict) -> str:
    """top3 딕셔너리 키 이름(class, label, name 등)에 관계없이 클래스명을 추출합니다."""
    if not isinstance(item, dict):
        return str(item)
    for key in ("class", "label", "class_name", "name"):
        if key in item and item[key] is not None:
            return str(item[key])
    for val in item.values():
        if isinstance(val, str):
            return val
    return "-"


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


def _crop_region_bytes(image_bytes: bytes, bbox: list) -> Optional[bytes]:
    """원본 이미지에서 탐지된 bbox 영역을 잘라내어 PNG 바이트로 반환합니다."""
    if not HAS_PIL or not bbox or len(bbox) != 4:
        return None
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        w, h = img.size
        x1 = max(0, min(w - 1, int(bbox[0])))
        y1 = max(0, min(h - 1, int(bbox[1])))
        x2 = max(x1 + 1, min(w, int(bbox[2])))
        y2 = max(y1 + 1, min(h, int(bbox[3])))
        cropped = img.crop((x1, y1, x2, y2))
        buf = io.BytesIO()
        cropped.save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        return None


def render_cnn_analytics(image_bytes: bytes, data: dict, backend_url: str, result_key: str):
    """ResNet-18 정밀 분류 결과에 대한 KPI, 크롭 갤러리, 확률 차트, Gemini 해설을 렌더링합니다."""
    top3 = data.get("top3", [])
    regions = data.get("regions", [])
    if not top3 and not regions:
        return

    full_pred = data.get("predicted_class", "-")
    full_conf = round(float(data.get("confidence", 0.0)), 1)
    img_w = max(1, int(data.get("width", 1)))
    img_h = max(1, int(data.get("height", 1)))
    total_area = float(img_w * img_h)

    # 1위-2위 확신도 격차(Confidence Margin) 계산
    if len(top3) >= 2:
        margin = round(_get_prob(top3[0]) - _get_prob(top3[1]), 1)
    else:
        margin = full_conf

    if margin >= 40.0:
        certainty_badge = "🟢 초고확신 (Clear Match)"
    elif margin >= 15.0:
        certainty_badge = "🟡 양호 (Confident)"
    else:
        certainty_badge = "🟠 유사 클래스 경합"

    st.divider()
    st.subheader("🔬 ResNet-18 정밀 분류 심층 분석 대시보드")

    # 1. 상단 4대 핵심 KPI 지표
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("전체 이미지 대표 예측", full_pred, f"신뢰도 {full_conf}%")
    m2.metric("1위-2위 확신도 격차", f"+{margin}%p", "Top-1 vs Top-2 Margin")
    m3.metric("모델 판별 확신 등급", certainty_badge)
    m4.metric("자동 식별 피사체", f"{len(regions)}개", data.get("animal_type", "객체 탐지 완료"))

    # 2. 자동 크롭(Crop) 객체 갤러리 & 전체 vs 부분 신뢰도 비교
    if regions:
        st.markdown("##### 🖼️ 자동 식별·크롭(Crop) 피사체 비교 갤러리")
        st.caption("배경 노이즈를 제거한 크롭 영역의 분류 신뢰도와 전체 이미지 대비 상승폭을 비교합니다.")
        display_regions = regions[:4]
        r_cols = st.columns(len(display_regions))
        for idx, reg in enumerate(display_regions):
            with r_cols[idx]:
                cropped_bytes = _crop_region_bytes(image_bytes, reg.get("bbox", []))
                if cropped_bytes:
                    st.image(cropped_bytes, use_container_width=True)
                reg_conf = round(float(reg.get("confidence", 0.0)), 1)
                diff = round(reg_conf - full_conf, 1)
                bx1, by1, bx2, by2 = reg.get("bbox", [0, 0, 0, 0])
                area_pct = round(((bx2 - bx1) * (by2 - by1) / total_area) * 100, 1)
                st.markdown(f"**[{reg.get('id', idx + 1)}] {reg.get('predicted_class', '-')}**")
                st.caption(f"크롭 신뢰도: **{reg_conf}%** ({diff:+.1f}%p) · 면적 {area_pct}%")

    st.markdown("<br>", unsafe_allow_html=True)

    # 현재 테마에 맞춘 차트 색상
    is_dark = st.session_state.get("ui_theme", "🌙 다크") == "🌙 다크"
    font_color = "#F8FAFC" if is_dark else "#0F172A"
    grid_color = "rgba(148, 163, 184, 0.2)" if is_dark else "rgba(100, 116, 139, 0.2)"
    primary_bar = "#38BDF8" if is_dark else "#0284C7"
    secondary_bar = "#64748B" if is_dark else "#94A3B8"

    col_c1, col_c2 = st.columns(2, gap="large")

    # 3-1. 좌측 차트: Top-3 클래스 확률 분포 (전체 이미지 vs 개별 크롭 영역 전환)
    with col_c1:
        st.markdown("**📊 Top-3 후보 클래스 확률 분포**")
        target_options = ["🌐 전체 이미지 (Full Image)"] + [
            f"🔍 [{r.get('id', i + 1)}] {r.get('predicted_class', '-')} (크롭 영역)"
            for i, r in enumerate(regions)
        ]
        selected_target = st.selectbox(
            "분석 대상 선택",
            target_options,
            key=f"cnn_target_sel_{result_key}",
            label_visibility="collapsed",
        )

        if selected_target == target_options[0]:
            active_top3 = top3
        else:
            sel_idx = target_options.index(selected_target) - 1
            active_top3 = regions[sel_idx].get("top3", top3)

        if active_top3:
            normalized_rows = [
                {"class": _get_label(item), "prob": _get_prob(item)}
                for item in active_top3
            ]
            df_t3 = pd.DataFrame(normalized_rows).iloc[::-1]

            if HAS_PLOTLY:
                bar_colors = [
                    primary_bar if i == len(df_t3) - 1 else secondary_bar
                    for i in range(len(df_t3))
                ]
                fig_t3 = go.Figure(
                    data=[
                        go.Bar(
                            x=df_t3["prob"].tolist(),
                            y=df_t3["class"].tolist(),
                            orientation="h",
                            text=[f"{p:.1f}%" for p in df_t3["prob"]],
                            textposition="outside",
                            textfont=dict(color=font_color, size=12),
                            marker=dict(color=bar_colors),
                        )
                    ]
                )
                fig_t3.update_layout(
                    height=310,
                    margin=dict(t=15, b=20, l=10, r=40),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color=font_color),
                    xaxis=dict(range=[0, 114], gridcolor=grid_color, title="예측 확률 (%)"),
                    yaxis=dict(gridcolor=grid_color),
                )
                st.plotly_chart(fig_t3, use_container_width=True)
            else:
                st.bar_chart(df_t3.set_index("class")["prob"])

    # 3-2. 우측 차트: 식별 영역별 분류 신뢰도 vs 화면 면적 점유율(%)
    with col_c2:
        st.markdown("**📐 식별 영역별 신뢰도 및 화면 점유율(%)**")
        st.caption("피사체가 화면에서 차지하는 면적 비율과 ResNet-18 분류 정확도를 비교합니다.")
        if regions and HAS_PLOTLY:
            reg_labels = [f"[{r.get('id', i + 1)}] {r.get('predicted_class', '-')}" for i, r in enumerate(regions)]
            reg_confs = [round(float(r.get("confidence", 0.0)), 1) for r in regions]
            reg_areas = []
            for r in regions:
                bx1, by1, bx2, by2 = r.get("bbox", [0, 0, 0, 0])
                reg_areas.append(round(((bx2 - bx1) * (by2 - by1) / total_area) * 100, 1))

            fig_reg = go.Figure(
                data=[
                    go.Bar(
                        name="분류 신뢰도 (%)",
                        x=reg_labels,
                        y=reg_confs,
                        text=[f"{c}%" for c in reg_confs],
                        textposition="outside",
                        marker_color="#10B981",
                    ),
                    go.Bar(
                        name="화면 면적 비율 (%)",
                        x=reg_labels,
                        y=reg_areas,
                        text=[f"{a}%" for a in reg_areas],
                        textposition="outside",
                        marker_color="#F59E0B",
                    ),
                ]
            )
            fig_reg.update_layout(
                barmode="group",
                height=310,
                margin=dict(t=20, b=20, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=font_color),
                yaxis=dict(range=[0, 115], gridcolor=grid_color, title="비율 (%)"),
                legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
            )
            st.plotly_chart(fig_reg, use_container_width=True)
        elif top3:
            fallback_df = pd.DataFrame(
                [{"class": _get_label(item), "prob": _get_prob(item)} for item in top3]
            )
            st.bar_chart(fallback_df.set_index("class")["prob"])

    # 4. Gemini AI 비전 전문가 분류 해설 브리핑
    brief_key = f"cnn_brief_{result_key}"
    if st.button("🤖 Gemini AI 비전 전문가 분류 해설 생성", type="primary", use_container_width=True):
        runner_up = _get_label(top3[1]) if len(top3) >= 2 else "없음"
        runner_prob = round(_get_prob(top3[1]), 1) if len(top3) >= 2 else 0.0
        prompt_text = (
            f"딥러닝 CNN(ResNet-18) 이미지 분류 결과를 컴퓨터 비전 전문가 관점에서 3~4줄로 핵심만 해설해 주세요. "
            f"최종 예측 클래스는 '{full_pred}'(신뢰도 {full_conf}%), 2순위 후보는 '{runner_up}'({runner_prob}%)이며 "
            f"자동 탐지된 객체 수는 {len(regions)}개입니다. 이 클래스의 대표적 시각 특징과 2순위 후보와 구별되는 포인트를 설명해 주세요."
        )
        t0 = time.perf_counter()
        with st.spinner("Gemini가 ResNet-18 분류 확률과 시각적 특징을 분석 중입니다..."):
            try:
                res = requests.post(
                    f"{backend_url}/api/webhook/reply",
                    json={
                        "author": "ResNet-18 비전 엔진",
                        "channel": "CNN 정밀 분류 리포트",
                        "content": prompt_text,
                    },
                    timeout=15,
                )
                elapsed = round(time.perf_counter() - t0, 2)
                if res.status_code == 200:
                    reply = _extract_clean_text(res.json().get("ai_reply", ""))
                    st.session_state[brief_key] = (reply, elapsed)
                else:
                    st.session_state[brief_key] = (
                        f"ResNet-18 모델이 해당 피사체를 '{full_pred}'({full_conf}%)로 분류했습니다. "
                        f"2순위 후보인 '{runner_up}'({runner_prob}%) 대비 +{margin}%p 높은 확신도를 보였습니다.",
                        elapsed,
                    )
            except Exception:
                st.session_state[brief_key] = (
                    f"ResNet-18 모델이 해당 피사체를 '{full_pred}'({full_conf}%)로 분류했으며, "
                    f"1위-2위 확신도 격차는 +{margin}%p입니다.",
                    0.0,
                )

    if brief_key in st.session_state:
        b_text, b_sec = st.session_state[brief_key]
        st.info(f"**💡 AI 비전 전문가 분류 해설** (⏱️ {b_sec}초)\n\n{b_text}")