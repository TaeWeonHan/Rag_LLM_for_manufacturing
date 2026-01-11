import streamlit as st
import os
import time
import random
import pandas as pd
import requests
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
# 👇 [수정] OpenAI 대신 다시 Ollama(로컬 모델) 사용
from langchain_community.chat_models import ChatOllama 
from langchain.prompts import PromptTemplate

# ==========================================
# 🔑 기본 설정
# ==========================================
st.set_page_config(page_title="Die-Casting SPC Dashboard", page_icon="🏭", layout="wide")

API_URL = "http://127.0.0.1:8000/predict_explain"

# ==========================================
# 📊 공정 스펙 정의 (기존 유지)
# ==========================================
PROCESS_SPECS = {
    # [속도 관련]
    "Velocity_1": {
        "desc": "저속 구간 속도", "unit": "m/s", 
        "min": 0.1420, "max": 0.1560, "target": 0.1490
    },
    "Velocity_2": {
        "desc": "중속 구간 속도", "unit": "m/s", 
        "min": 0.1680, "max": 0.1705, "target": 0.1690
    },
    "Velocity_3": {
        "desc": "고속 구간 속도", "unit": "m/s", 
        "min": 0.1800, "max": 0.2055, "target": 0.1920
    },
    "High_Velocity": {
        "desc": "사출 고속", "unit": "m/s", 
        "min": 0.5000, "max": 0.8040, "target": 0.6500 # 0.0은 너무 낮아 하한 조정
    },
    
    # [압력 관련]
    "Cylinder_Pressure": {
        "desc": "실린더 압력", "unit": "bar", 
        "min": 110.0, "max": 114.0, "target": 112.0
    },
    "Casting_Pressure": {
        "desc": "주조 압력", "unit": "bar", 
        "min": 255.0, "max": 530.5, "target": 390.0
    },
    "Clamping_Force": {
        "desc": "형체력", "unit": "ton", 
        "min": 249.5, "max": 358.0, "target": 300.0
    },

    # [시간/기타]
    "Biscuit_Thickness": {
        "desc": "비스켓 두께", "unit": "mm", 
        "min": 12.0, "max": 25.0, "target": 18.5
    },
    "Cycle_Time": {
        "desc": "사이클 타임", "unit": "s", 
        "min": 34.0, "max": 153.0, "target": 45.0
    },
    "Spray_Time": {
        "desc": "스프레이 시간", "unit": "s", 
        "min": 8.55, "max": 12.20, "target": 10.3
    },
    
    # [나머지 변수 (기본값 유지 또는 파생)]
    "Rapid_Rise_Time": {"desc": "급상승 시간", "unit": "ms", "min": 0.0, "max": 0.01, "target": 0.003},
    "Pressure_Rise_Time": {"desc": "압력 상승 시간", "unit": "ms", "min": 0.0, "max": 0.01, "target": 0.005},
    "Spray_1_Time": {"desc": "스프레이1", "unit": "s", "min": 1.0, "max": 2.0, "target": 1.5},
    "Spray_2_Time": {"desc": "스프레이2", "unit": "s", "min": 0.8, "max": 2.2, "target": 1.5},
}

INITIAL_RANGES = {
    "Velocity_1": (0.1, 0.3),
    "Velocity_2": (0.1, 0.3),
    "Velocity_3": (0.1, 0.3),
    "High_Velocity": (1.5, 3.0),
    "Cylinder_Pressure": (150, 250),
    "Rapid_Rise_Time": (0.005, 0.02),
    "Biscuit_Thickness": (10, 20),
    "Clamping_Force": (200, 400),
    "Cycle_Time": (18, 30),
    "Pressure_Rise_Time": (0.02, 0.08),
    "Casting_Pressure": (700, 1100),
    "Spray_Time": (3, 7),
    "Spray_1_Time": (1, 3),
    "Spray_2_Time": (1, 3),
}

GROUP_VELOCITY = ["Velocity_1", "Velocity_2", "Velocity_3", "High_Velocity"]
GROUP_PRESSURE = ["Cylinder_Pressure", "Casting_Pressure", "Clamping_Force"]
GROUP_TIME = ["Cycle_Time", "Spray_Time", "Pressure_Rise_Time", "Rapid_Rise_Time"]

def generate_warmup_data(step, total_steps=40):
    data = {}
    progress = step / total_steps 
    for key, spec in PROCESS_SPECS.items():
        target_val = spec["target"]
        if key in INITIAL_RANGES:
            init_min, init_max = INITIAL_RANGES[key]
            random_val = random.uniform(init_min, init_max)
        else:
            random_val = random.uniform(target_val * 0.8, target_val * 1.2)
        current_val = (random_val * (1 - progress)) + (target_val * progress)
        final_noise = random.uniform(-target_val*0.005, target_val*0.005)
        data[key] = current_val + final_noise
    return data

def analyze_deviation(key, value):
    spec = PROCESS_SPECS.get(key)
    if not spec: return "분석 불가", "gray", 0
    half_range = (spec["max"] - spec["min"]) / 2
    deviation = abs(value - spec["target"])
    risk_score = (deviation / half_range) * 100 if half_range > 0 else 0
    if value < spec["min"] or value > spec["max"]:
        return "🚨 위험", "red", risk_score
    elif risk_score < 30:
        return "✅ 최적", "green", risk_score
    elif risk_score < 70:
        return "⚠️ 양호", "blue", risk_score
    else:
        return "🚧 주의", "orange", risk_score

# ==========================================
# 🧠 RAG 시스템 로드 (로컬 LLM 적용)
# ==========================================
@st.cache_resource
def load_agents():
    embeddings = HuggingFaceEmbeddings(model_name="jhgan/ko-sbert-nli")
    if not os.path.exists("./chroma_db"): 
        st.error("⚠️ 학습된 데이터(chroma_db)가 없습니다. ingest.py를 먼저 실행하세요.")
        return None, None

    db = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
    
    # 📝 [핵심 기능] 문서 필터링 (그대로 유지)
    # 진단 Agent: 'diagnosis' 태그 문서만 검색 (k=4로 충분한 문맥 확보)
    retriever_diag = db.as_retriever(
        search_kwargs={"k": 4, "filter": {"category": "diagnosis"}}
    )
    
    # 조치 Agent: 'action' 태그 문서만 검색
    retriever_action = db.as_retriever(
        search_kwargs={"k": 2, "filter": {"category": "action"}}
    )
    
    # 📝 [수정] 로컬 모델(Ollama)로 복귀
    # qwen2.5:1.5b 모델 사용 (사용자 환경에 맞춤)
    llm = ChatOllama(model="qwen2.5:1.5b", temperature=0)

    # 1. Diagnosis Agent 프롬프트
    diag_template = """
    당신은 다이캐스팅 공정 데이터 분석 전문가입니다.
    사용자의 [질문]과 [Detection 이력 데이터]를 분석하여 답변하십시오.

    [분석 가이드]:
    1. '정상 진입 시점'을 물으면, 이력 데이터에서 'Trial' -> 'Normal'로 바뀌는 시간을 찾으십시오.
    2. 판단의 근거는 검색된 [참고 문서]의 '판단 기준' 및 '원인 DB'를 사용하십시오.
    3. 없는 사실을 지어내지 말고, 데이터와 문서에 기반해서만 답하십시오.
    
    [참고 문서(RAG)]:
    {context}
    
    [질문 및 데이터]:
    {question}
    
    답변 형식:
    - **진단 결과**: (명확한 시점 및 횟수)
    - **상세 원인**: (참고 문서를 인용한 근거 설명)
    """
    
    # 2. Action Agent 프롬프트
    action_template = """
    당신은 대한민국 제조 현장의 설비 조치 전문가(Engineer)입니다.
    아래 [진단 결과]를 해결하기 위한 구체적인 작업 지시 사항을 한국어로 작성하십시오.
    
    [참고 매뉴얼(RAG)]:
    {context}
    
    [진단 결과]:
    {question}
    
    작성 가이드:
    1. 반드시 **한국어**로 작성하십시오.
    2. 작업자가 즉시 실행할 수 있도록 명령조(~하십시오)로 작성하세요.
    3. 구체적인 파라미터 조절이나 점검 부위를 명시하세요.
    """
    
    diag_chain = RetrievalQA.from_chain_type(
        llm=llm, chain_type="stuff", retriever=retriever_diag, 
        chain_type_kwargs={"prompt": PromptTemplate(template=diag_template, input_variables=["context", "question"])}
    )

    action_chain = RetrievalQA.from_chain_type(
        llm=llm, chain_type="stuff", retriever=retriever_action,
        chain_type_kwargs={"prompt": PromptTemplate(template=action_template, input_variables=["context", "question"])}
    )
    
    return diag_chain, action_chain

diagnosis_agent, action_agent = load_agents()

# ==========================================
# 🎨 UI 구성 (여기서부터 파일 끝까지 덮어쓰세요)
# ==========================================
st.title("🏭 Smart Die-Casting Dashboard")

top_col = st.columns([1, 1]) 

# --- 왼쪽: 모니터링 패널 ---
with top_col[0]:
    st.subheader("1️⃣ Real-time Monitor")
    col_ctrl = st.columns([0.3, 0.7])
    
    # 🔑 [수정] key를 추가하여 중복 오류 방지 (혹시 모를 충돌 대비)
    start_btn = col_ctrl[0].button("▶️ 가동 (Auto)", key="btn_start_main")
    stop_btn = col_ctrl[1].button("⏹️ 정지", key="btn_stop_main")
    
    # 👇 [추가] 공정 단계(Phase) 표시용 자리 (가열 vs 생산)
    phase_placeholder = st.empty()
    
    status_placeholder = st.empty()
    progress_bar = st.progress(0)
    table_placeholder = st.empty()

# --- 오른쪽: AI Agent 패널 ---
with top_col[1]:
    st.subheader("2️⃣ Diagnosis Agent (Analysis)")
    
    # 높이 조절 (450px)
    chat_container = st.container(height=450)
    
    if "messages" not in st.session_state:
        st.session_state["messages"] = [{
            "role": "assistant", 
            "content": """👋 안녕하세요! 설비 데이터 분석 AI입니다.
원하시는 분석 내용을 선택하거나 질문해주세요.
            
**[추천 질문]**
- 1. 정상(Normal) 단계로 진입한 시점과 그 근거는?
- 2. 다시 가생산(Trial)으로 떨어진 횟수와 원인은?
- 3. 현재 상태가 공정 표준 가이드라인을 만족하는가?
"""
        }]
    
    with chat_container:
        for msg in st.session_state["messages"]:
            st.chat_message(msg["role"]).write(msg["content"])
            
    # 채팅 입력
    user_input = st.chat_input("질문을 입력하세요...")
    
    st.divider()
    st.subheader("3️⃣ Action Agent (Solution)")
    
    if "last_diagnosis" in st.session_state:
        if st.button("🛠️ 조치 방안(Action Plan) 생성", type="primary", use_container_width=True):
            if action_agent:
                with st.spinner("매뉴얼 검색 및 조치사항 생성 중..."):
                    try:
                        action_res = action_agent.invoke({"query": st.session_state["last_diagnosis"]})
                        st.session_state["action_result"] = action_res["result"]
                    except Exception as e:
                        st.error(f"Action Agent Error: {e}")
            else:
                st.error("AI 모델이 로드되지 않았습니다.")

    if "action_result" in st.session_state:
        st.success(f"**[작업 지시서]**\n\n{st.session_state['action_result']}")


# ==========================================
# 🤖 AI 챗봇 로직
# ==========================================
def process_diagnosis(user_query):
    current_data = st.session_state.get("sensor_data", {})
    step_logs = st.session_state.get("step_logs", [])
    
    # 1. 최근 로그 가져오기
    history_text = "\n".join(step_logs[-10:]) 

    # 2. [핵심 추가] 전체 로그에서 최초 '정상' 진입 시점 찾기
    first_normal_step = "아직 정상 단계에 진입하지 않음"
    for log in step_logs:
        if "정상" in log:
            # "Step 15: ✅ 정상" 형태에서 "Step 15"만 추출
            first_normal_step = log.split(":")[0] 
            break

    # 3. 컨텍스트에 '최초 정상 진입 시점'을 명시적으로 주입
    data_context = f"""
    [공정 상태 요약]
    - 최초 정상 진입 시점: {first_normal_step} (이 정보를 최우선으로 참고할 것)
    - 현재 진행 단계: Step {len(step_logs)}
    
    [최근 10 Step 로그]
    {history_text}

    [현재 센서값]
    - Casting Pressure: {current_data.get('Casting_Pressure', 0):.2f}
    - Velocity_1: {current_data.get('Velocity_1', 0):.3f}
    - High_Velocity: {current_data.get('High_Velocity', 0):.3f}
    - Cycle_Time: {current_data.get('Cycle_Time', 0):.2f}
    """

    # 4. 프롬프트에 '가짜 시간 금지' 지침 추가
    full_query = f"""
    [지시사항]
    1. 답변 시 구체적인 시간(예: 13:20:00)을 지어내지 마십시오.
    2. 반드시 위 [공정 상태 요약]에 있는 'Step 번호'를 시점으로 사용하십시오.
    
    {data_context}
    사용자 질문: {user_query}
    """
    
    if diagnosis_agent:
        try:
            response = diagnosis_agent.invoke({"query": full_query})
            return response["result"]
        except Exception as e:
            return f"분석 오류: {e}"
    return "AI 로드 실패"

if user_input:
    st.session_state["messages"].append({"role": "user", "content": user_input})
    with chat_container:
        st.chat_message("user").write(user_input)
        
    with chat_container:
        with st.spinner("Diagnosis Agent 분석 중..."):
            diag_response = process_diagnosis(user_input)
            st.chat_message("assistant").write(diag_response)
            
    st.session_state["last_diagnosis"] = diag_response
    st.session_state["messages"].append({"role": "assistant", "content": diag_response})
    st.rerun()

# ==========================================
# 📈 하단 그래프
# ==========================================
st.divider()
st.subheader("4️⃣ Real-time Trend Dashboard")
chart_col = st.columns(3)
with chart_col[0]:
    st.markdown("**📈 속도(Velocity) 트렌드**")
    chart_vel_placeholder = st.empty()
with chart_col[1]:
    st.markdown("**📉 압력(Pressure) 트렌드**")
    chart_press_placeholder = st.empty()
with chart_col[2]:
    st.markdown("**⏱️ 시간(Time) 트렌드**")
    chart_time_placeholder = st.empty()

# ==========================================
# 🔄 메인 실행 로직 (시뮬레이션 & 시각화 유지)
# ==========================================

# 1. 헬퍼 함수: 테이블 및 그래프 그리기 (중복 제거용)
def render_dashboard(current_data, history_df, is_production):
    # (1) 공정 단계 플래그 표시
    if is_production:
        phase_placeholder.markdown(
            """
            <div style="background-color: #2e7d32; color: white; padding: 10px; border-radius: 5px; text-align: center; margin-bottom: 10px;">
                <h3>🏭 생산 모드 (PRODUCTION)</h3>
                <p>정상 양산 공정 진행 중</p>
            </div>
            """, unsafe_allow_html=True
        )
    else:
        phase_placeholder.markdown(
            """
            <div style="background-color: #ed6c02; color: white; padding: 10px; border-radius: 5px; text-align: center; margin-bottom: 10px;">
                <h3>🔥 예열 모드 (WARMING UP)</h3>
                <p>금형 온도 승온 중 (가생산)</p>
            </div>
            """, unsafe_allow_html=True
        )

    # (2) 테이블 그리기
    spc_list = []
    for k, v in current_data.items():
        analysis, _, _ = analyze_deviation(k, v)
        spec = PROCESS_SPECS[k]
        spc_list.append({
            "항목": k, "현재값": f"{v:.3f}", "단위": spec["unit"],
            "상태": analysis, "목표값": spec["target"]
        })
    
    def color_map(val):
        if "위험" in str(val): return "background-color: #ffcccc"
        if "최적" in str(val): return "background-color: #ccffcc"
        if "양호" in str(val): return "background-color: #e6f7ff"
        if "주의" in str(val): return "background-color: #fff4cc"
        return ""

    table_df = pd.DataFrame(spc_list)
    table_placeholder.dataframe(
        table_df.style.map(color_map, subset=["상태"]),
        use_container_width=True,
        height=300,
        hide_index=True
    )

    # (3) 그래프 그리기
    if not history_df.empty:
        chart_vel_placeholder.line_chart(history_df[GROUP_VELOCITY], height=200)
        chart_press_placeholder.line_chart(history_df[GROUP_PRESSURE], height=200)
        chart_time_placeholder.line_chart(history_df[GROUP_TIME], height=200)

# 2. 실행 버튼 클릭 시 (애니메이션 동작)
if start_btn:
    st.session_state["history"] = []
    st.session_state["step_logs"] = [] 
    st.session_state["production_active"] = False # 초기화
    
    if "action_result" in st.session_state:
        del st.session_state["action_result"]
    
    # 애니메이션 루프
    for i in range(1, 41):
        raw_data = generate_warmup_data(step=i, total_steps=40)
        
        # 데이터 저장
        st.session_state["sensor_data"] = raw_data
        st.session_state["history"].append(raw_data)
        history_df = pd.DataFrame(st.session_state["history"])
        
        # API 호출 시뮬레이션
        try:
            res = requests.post(API_URL, json=raw_data, timeout=0.2)
            if res.status_code == 200:
                res_json = res.json()
                status = res_json.get("status", "UNKNOWN")
            else:
                status = "NORMAL" if i > 20 else "TRIAL"
        except:
            status = "NORMAL" if i > 20 else "TRIAL"

        # Latch 로직 (한번 NORMAL이면 계속 유지)
        if status == "NORMAL":
            st.session_state["production_active"] = True

        # 로그 생성
        timestamp = time.strftime("%H:%M:%S")
        log_summary = f"[{timestamp}] Step {i}: Status={status}"
        st.session_state["step_logs"].append(log_summary)

        # 상태 메시지 업데이트
        if status == "NORMAL":
            status_placeholder.success(f"Step [{i}/40]: ✅ 정상 판정")
        else:
            status_placeholder.warning(f"Step [{i}/40]: ⚠️ 비정상/가열 감지")
        progress_bar.progress(i / 40)

        # 화면 갱신
        render_dashboard(raw_data, history_df, st.session_state["production_active"])
        
        time.sleep(0.1)  # 속도 조절

    status_placeholder.success("✅ 데이터 수집 완료. 오른쪽에서 AI 진단을 시작하세요.")

# 3. 버튼이 눌리지 않았어도, 과거 데이터가 있으면 화면 유지
elif "history" in st.session_state and st.session_state["history"]:
    # 가장 마지막 데이터 가져오기
    last_data = st.session_state["history"][-1]
    history_df = pd.DataFrame(st.session_state["history"])
    
    is_prod = st.session_state.get("production_active", False)

    # 상태바 및 프로그레스바 유지
    status_placeholder.info("⏸️ 대기 중 (이전 데이터 유지됨)")
    progress_bar.progress(100)
    
    # 대시보드 다시 그리기
    render_dashboard(last_data, history_df, is_prod)