# config.py
"""
다이캐스팅 예지보전 RandomForest 모델 설정 파일
"""

# =====================
# 데이터 관련 설정
# =====================

# 원본 CSV 경로
DATA_PATH = r"C:\Users\hanta\OneDrive\문서\대외활동\dacon_manufacturing_ai_contest\agent_test_1\agent_test\DieCasting_Raw_Data.csv"

# 타겟(종속변수) 컬럼명
TARGET_COL = "Machine_Status"

# 분석에서 제거할 컬럼들
DROP_COLS = ["Shot", "_id"]

# 학습/테스트 데이터 비율
TEST_SIZE = 0.3

# 랜덤 시드 고정
RANDOM_STATE = 42
SMOTE_RANDOM_STATE = 42

# MinMaxScaler 범위
SCALER_FEATURE_RANGE = (0, 1)

# 변수 중요도 출력
TOP_K = 3

# =====================
# Bayesian Optimization 설정
# =====================

# RandomForest 하이퍼파라미터 탐색 범위
PBOUNDS = {
    "n_estimators": (1, 200),
    "max_depth": (2, 25),
    "min_samples_split": (2, 20),
    "min_samples_leaf": (1, 10),
    "max_leaf_nodes": (2, 25),
}

# Bayesian Optimization 반복/초기 탐색 설정
BO_INIT_POINTS = 5
BO_N_ITER = 20
BO_ACQ = "ei"
BO_XI = 0.01

# =====================
# 모델 저장 경로
# =====================

MODEL_PATH = "diecasting_rf_model.joblib"