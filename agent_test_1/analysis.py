import pandas as pd
import joblib
import numpy as np

# 1. 설정 (경로 확인 필요)
MODEL_PATH = "diecasting_rf_model.joblib"
DATA_PATH = r"C:\Users\hanta\OneDrive\문서\대외활동\dacon_manufacturing_ai_contest\agent_test_1\agent_test\DieCasting_Raw_Data.csv"  # 원본 데이터 경로 (config.py 참조)

def get_model_optimal_ranges():
    # 2. 모델 및 데이터 로드
    print("🔄 모델과 데이터를 로드 중입니다...")
    artifacts = joblib.load(MODEL_PATH)
    
    # joblib 저장 방식에 따라 불러오는 법이 다를 수 있음 (api.py 참고하여 조정)
    if isinstance(artifacts, dict):
        model = artifacts["model"]
        scaler = artifacts["scaler"]
        feature_cols = artifacts["feature_cols"]
    else:
        # 만약 dict가 아니라면 직접 할당 (상황에 맞게 수정)
        model = artifacts
        scaler = None 
        feature_cols = None # 이 경우 별도 지정 필요

    # 데이터 로드
    df = pd.read_csv(DATA_PATH)
    
    # 불필요 컬럼 제거 (config.py 참고)
    if "Shot" in df.columns: df = df.drop(columns=["Shot"])
    if "_id" in df.columns: df = df.drop(columns=["_id"])
    
    # X (입력)와 y (타겟) 분리
    # 타겟 컬럼이 'Machine_Status'라고 가정
    X = df[feature_cols]
    
    # 3. 데이터 스케일링 (모델 학습시 스케일링을 했다면 필수)
    if scaler:
        X_scaled = scaler.transform(X)
    else:
        X_scaled = X

    # 4. 모델 예측 (확률값 추출)
    # classes_ 순서 확인: 보통 0: Abnormal, 1: Normal (알파벳 순서거나 학습 시 정해짐)
    # 여기서는 'Normal'이 1번 인덱스라고 가정 (확인 필요)
    try:
        normal_idx = list(model.classes_).index("Normal")
    except:
        normal_idx = 1 # 에러나면 통상적으로 1로 가정

    probs = model.predict_proba(X_scaled)[:, normal_idx]

    # 5. '확실한 정상(High Confidence Normal)' 데이터 필터링
    # 모델이 90% 이상 확신하는 데이터만 추출
    CONFIDENCE_THRESHOLD = 0.90
    high_conf_indices = np.where(probs >= CONFIDENCE_THRESHOLD)[0]
    
    if len(high_conf_indices) == 0:
        print("⚠️ 확실한 정상 데이터(90% 이상)가 없습니다. 기준을 80%로 낮춥니다.")
        CONFIDENCE_THRESHOLD = 0.80
        high_conf_indices = np.where(probs >= CONFIDENCE_THRESHOLD)[0]

    # 원본 데이터에서 해당 인덱스 추출 (스케일링 된 값 말고, 우리가 읽을 수 있는 원본 값)
    optimal_df = df.iloc[high_conf_indices][feature_cols]

    print(f"\n✅ 분석 대상: 전체 {len(df)}개 중 모델이 '정상'으로 확신한 {len(optimal_df)}개 데이터 분석")
    print(f"🎯 기준 신뢰도: {CONFIDENCE_THRESHOLD*100}%\n")

    # 6. 통계적 범위 산출 (IQR 방식: 하위 25% ~ 상위 75%)
    # 이상치(Outlier)를 제외한 '안정적 범위'를 구하기 위해 Min/Max 대신 Q1/Q3 사용 추천
    stats = optimal_df.describe(percentiles=[0.05, 0.25, 0.75, 0.95]).T
    
    # 결과 정리
    optimal_ranges = {}
    print(f"{'변수명':<20} | {'최적 하한(Q1)':<12} ~ {'최적 상한(Q3)':<12} | {'평균(Mean)':<12}")
    print("-" * 70)
    
    for col, row in stats.iterrows():
        lower_bound = row['25%'] # 또는 좀 더 넓게 보려면 '5%'
        upper_bound = row['75%'] # 또는 좀 더 넓게 보려면 '95%'
        mean_val = row['mean']
        
        optimal_ranges[col] = (lower_bound, upper_bound)
        
        print(f"{col:<20} | {lower_bound:<12.4f} ~ {upper_bound:<12.4f} | {mean_val:<12.4f}")

    return optimal_ranges

if __name__ == "__main__":
    ranges = get_model_optimal_ranges()