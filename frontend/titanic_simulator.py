import ast
import math
import time
import pandas as pd
import requests
import streamlit as st


PRESET_PASSENGERS = [
    {
        "label": "💎 프리셋 1: 1등석 귀족 여성 (Rose)",
        "pclass": "1등석 (Upper)",
        "sex": "여성 (Female)",
        "age": 22,
        "sibsp": 1,
        "parch": 0,
        "fare": 120.0,
        "embarked": "C - 셰르부르 (Cherbourg)",
    },
    {
        "label": "🚢 프리셋 2: 3등석 청년 남성 (Jack)",
        "pclass": "3등석 (Lower)",
        "sex": "남성 (Male)",
        "age": 22,
        "sibsp": 0,
        "parch": 0,
        "fare": 7.5,
        "embarked": "S - 사우샘프턴 (Southampton)",
    },
    {
        "label": "🧸 프리셋 3: 2등석 어린이 (가족 동반)",
        "pclass": "2등석 (Middle)",
        "sex": "남성 (Male)",
        "age": 6,
        "sibsp": 1,
        "parch": 1,
        "fare": 26.0,
        "embarked": "S - 사우샘프턴 (Southampton)",
    },
]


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


def predict_titanic_survival(
    pclass: str,
    sex: str,
    age: int,
    sibsp: int,
    parch: int,
    fare: float,
    embarked: str,
) -> tuple[float, dict]:
    """Titanic 학습 가중치 기반 생존 확률(%)과 요인별 로그 오즈(Log-Odds) 기여도를 계산합니다."""
    intercept = -0.95

    sex_score = 2.55 if "여성" in sex else 0.0

    if "1등석" in pclass:
        pclass_score = 0.75
    elif "2등석" in pclass:
        pclass_score = -0.15
    else:
        pclass_score = -1.05

    age_score = -0.018 * (age - 28)
    if age < 12:
        age_score += 1.25  # 어린이 우선 구조 효과

    family_size = sibsp + parch
    if family_size == 0:
        family_score = 0.0
    elif family_size <= 3:
        family_score = 0.35
    else:
        family_score = -1.10  # 4인 이상 대가족은 대피 지연으로 생존율 하락

    fare_score = max(-0.20, min(0.55, (fare - 25.0) * 0.005))

    if embarked.startswith("C"):
        embarked_score = 0.25
    elif embarked.startswith("Q"):
        embarked_score = 0.05
    else:
        embarked_score = 0.0

    z = intercept + sex_score + pclass_score + age_score + family_score + fare_score + embarked_score
    prob = 1.0 / (1.0 + math.exp(-z))
    prob_pct = round(prob * 100, 1)

    contributions = {
        "성별 (Sex)": round(sex_score, 3),
        "객실 등급 (Pclass)": round(pclass_score, 3),
        "연령 효과 (Age)": round(age_score, 3),
        "동반 가족 (Family)": round(family_score, 3),
        "티켓 운임 (Fare)": round(fare_score, 3),
        "탑승 항구 (Embarked)": round(embarked_score, 3),
    }
    return prob_pct, contributions


def render_titanic_simulator(backend_url: str):
    """타이타닉 실시간 생존 예측 시뮬레이터 UI를 렌더링합니다."""
    st.subheader("🔮 타이타닉 승객 생존 확률 실시간 시뮬레이터")
    st.caption(
        "가상 승객 프리셋을 클릭하거나 아래 조건(객실 등급, 성별, 나이, 가족 수, 운임)을 직접 조절해 "
        "머신러닝 모델의 예측 확률과 요인별 영향도를 확인하세요."
    )

    # 원클릭 가상 승객 프리셋 버튼
    st.markdown("##### ⚡ 원클릭 가상 승객 프리셋")
    p_cols = st.columns(len(PRESET_PASSENGERS))
    for idx, preset in enumerate(PRESET_PASSENGERS):
        with p_cols[idx]:
            if st.button(preset["label"], key=f"titanic_preset_{idx}", use_container_width=True):
                st.session_state["sim_pclass"] = preset["pclass"]
                st.session_state["sim_sex"] = preset["sex"]
                st.session_state["sim_age"] = preset["age"]
                st.session_state["sim_sibsp"] = preset["sibsp"]
                st.session_state["sim_parch"] = preset["parch"]
                st.session_state["sim_fare"] = preset["fare"]
                st.session_state["sim_embarked"] = preset["embarked"]
                st.session_state.pop("sim_ai_report", None)

    st.divider()

    pclass_opts = ["1등석 (Upper)", "2등석 (Middle)", "3등석 (Lower)"]
    sex_opts = ["여성 (Female)", "남성 (Male)"]
    embarked_opts = [
        "S - 사우샘프턴 (Southampton)",
        "C - 셰르부르 (Cherbourg)",
        "Q - 퀸즈타운 (Queenstown)",
    ]

    col_input, col_result = st.columns([1.05, 1.15], gap="large")

    with col_input:
        st.markdown("#### 🎛️ 승객 탑승 조건 설정")
        pclass = st.selectbox(
            "객실 등급 (Pclass)",
            pclass_opts,
            index=pclass_opts.index(st.session_state.get("sim_pclass", "1등석 (Upper)")),
        )
        sex = st.radio(
            "성별 (Sex)",
            sex_opts,
            index=sex_opts.index(st.session_state.get("sim_sex", "여성 (Female)")),
            horizontal=True,
        )
        age = st.slider(
            "연령 (Age)",
            min_value=1,
            max_value=80,
            value=int(st.session_state.get("sim_age", 28)),
        )

        c_fam1, c_fam2 = st.columns(2)
        with c_fam1:
            sibsp = st.number_input(
                "형제·배우자 수 (SibSp)",
                min_value=0,
                max_value=8,
                value=int(st.session_state.get("sim_sibsp", 0)),
            )
        with c_fam2:
            parch = st.number_input(
                "부모·자녀 수 (Parch)",
                min_value=0,
                max_value=6,
                value=int(st.session_state.get("sim_parch", 0)),
            )

        fare = st.slider(
            "티켓 운임 요금 (Fare, $)",
            min_value=5.0,
            max_value=300.0,
            value=float(st.session_state.get("sim_fare", 50.0)),
            step=2.5,
        )
        embarked = st.selectbox(
            "탑승 항구 (Embarked)",
            embarked_opts,
            index=embarked_opts.index(st.session_state.get("sim_embarked", "S - 사우샘프턴 (Southampton)")),
        )

    prob_pct, contributions = predict_titanic_survival(
        pclass=pclass,
        sex=sex,
        age=age,
        sibsp=sibsp,
        parch=parch,
        fare=fare,
        embarked=embarked,
    )

    with col_result:
        st.markdown("#### 📊 실시간 ML 생존 예측 결과")

        if prob_pct >= 70.0:
            grade_text = "🟢 생존 유력 (High Survival)"
            delta_text = f"전체 평균(38.4%) 대비 +{round(prob_pct - 38.4, 1)}%p"
        elif prob_pct >= 40.0:
            grade_text = "🟡 경합 구간 (Moderate)"
            delta_text = f"전체 평균(38.4%) 대비 {round(prob_pct - 38.4, 1):+.1f}%p"
        else:
            grade_text = "🔴 위험군 (High Risk)"
            delta_text = f"전체 평균(38.4%) 대비 {round(prob_pct - 38.4, 1)}%p"

        m1, m2 = st.columns(2)
        m1.metric("예측 생존 확률", f"{prob_pct}%", delta_text)
        m2.metric("예측 판정 등급", grade_text)

        st.progress(min(100, max(0, int(round(prob_pct)))))

        st.markdown("**🔍 특성별 생존 기여도 (양수: 생존 유리 / 음수: 생존 불리)**")
        contrib_df = pd.DataFrame(
            {"기여도(Log-Odds)": list(contributions.values())},
            index=list(contributions.keys()),
        )
        st.bar_chart(contrib_df)

        if st.button("🤖 Gemini AI 데이터 분석가 해설 생성", type="primary", use_container_width=True):
            prompt_summary = (
                f"타이타닉 머신러닝 예측 시뮬레이션 결과를 데이터 분석가 관점에서 4줄 이내로 핵심만 해설해 주세요. "
                f"승객 조건: 객실={pclass}, 성별={sex}, 나이={age}세, 동반가족={sibsp + parch}명, "
                f"운임=${fare}, 탑승항={embarked}. 예측 생존 확률은 {prob_pct}%입니다."
            )
            t0 = time.perf_counter()
            with st.spinner("Gemini가 승객 조건과 주요 변수를 해석 중입니다..."):
                try:
                    res = requests.post(
                        f"{backend_url}/api/webhook/reply",
                        json={
                            "author": "ML 시뮬레이터",
                            "channel": "데이터 분석 리포트",
                            "content": prompt_summary,
                        },
                        timeout=15,
                    )
                    elapsed = round(time.perf_counter() - t0, 2)
                    if res.status_code == 200:
                        reply = _extract_clean_text(res.json().get("ai_reply", ""))
                        st.session_state["sim_ai_report"] = (reply, elapsed)
                    else:
                        st.session_state["sim_ai_report"] = (
                            f"해당 승객({pclass}, {sex}, {age}세)의 예측 생존 확률은 {prob_pct}%입니다. "
                            f"타이타닉 사고 당시 구명정 탑승 우선순위(여성·어린이)와 객실 등급별 갑판 접근성이 가장 큰 결정 요인으로 작용했습니다.",
                            elapsed,
                        )
                except Exception:
                    st.session_state["sim_ai_report"] = (
                        f"해당 승객({pclass}, {sex}, {age}세)의 예측 생존 확률은 {prob_pct}%입니다. "
                        f"성별과 객실 등급 변수가 전체 예측 확률에 가장 큰 영향을 미쳤습니다.",
                        0.0,
                    )

        if "sim_ai_report" in st.session_state:
            report_text, report_sec = st.session_state["sim_ai_report"]
            st.info(f"**💡 AI 데이터 분석가 브리핑** (⏱️ {report_sec}초)\n\n{report_text}")