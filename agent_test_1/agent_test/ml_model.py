# model.py
"""
다이캐스팅 예지보전 RandomForest 모델 학습/저장/로드 로직
"""

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split, cross_validate
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, make_scorer

from imblearn.over_sampling import SMOTE
from bayes_opt import BayesianOptimization

from config import (
    DATA_PATH,
    TARGET_COL,
    DROP_COLS,
    TEST_SIZE,
    RANDOM_STATE,
    SMOTE_RANDOM_STATE,
    SCALER_FEATURE_RANGE,
    PBOUNDS,
    BO_INIT_POINTS,
    BO_N_ITER,
    BO_ACQ,
    BO_XI,
    MODEL_PATH,
)


# =========================
# 1. 데이터 로드 & 전처리
# =========================

def load_and_preprocess():
    """
    CSV 로드 → 불필요 컬럼 제거 → 결측치 제거 →
    (X, y 분리) → X만 스케일링 →
    train/test 분리 → SMOTE →
    (X_train_over, y_train_over, test_x, test_y, scaler, feature_cols)
    """
    dc_data = pd.read_csv(DATA_PATH)

    # 불필요 컬럼 제거
    dc_data = dc_data.drop(DROP_COLS, axis=1)

    # 결측치 제거
    dc_data = dc_data.dropna().reset_index(drop=True)

    # ✅ 1) 먼저 원본 스케일에서 X, y 분리
    X_raw = dc_data.drop(columns=[TARGET_COL])
    y = dc_data[TARGET_COL]

    # ✅ 2) 스케일러는 X만 fit
    scaler = MinMaxScaler(feature_range=SCALER_FEATURE_RANGE)
    X_scaled_array = scaler.fit_transform(X_raw)
    X_scaled = pd.DataFrame(X_scaled_array, columns=X_raw.columns)

    # ✅ 3) feature_cols는 입력 변수 이름만
    feature_cols = X_scaled.columns.tolist()

    # ✅ 4) train / test 분리 (y는 그대로 사용)
    train_x, test_x, train_y, test_y = train_test_split(
        X_scaled, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )

    # ✅ 5) SMOTE
    smote = SMOTE(random_state=SMOTE_RANDOM_STATE)
    X_train_over, y_train_over = smote.fit_resample(train_x, train_y)

    return X_train_over, y_train_over, test_x, test_y, scaler, feature_cols

# =================================
# 2. Bayesian Optimization 목적함수
# =================================

def make_rf_objective(X_train_over, y_train_over):
    """Bayesian Optimization용 목적함수 생성"""

    def rf_cv(
        n_estimators,
        max_depth,
        min_samples_split,
        min_samples_leaf,
        max_leaf_nodes,
    ):
        model = RandomForestClassifier(
            n_estimators=int(round(n_estimators)),
            max_depth=int(round(max_depth)),
            min_samples_split=int(round(min_samples_split)),
            min_samples_leaf=int(round(min_samples_leaf)),
            max_leaf_nodes=int(round(max_leaf_nodes)),
            random_state=RANDOM_STATE,
        )

        scoring = {"f1_score": make_scorer(f1_score)}
        result = cross_validate(
            model,
            X_train_over,
            y_train_over,
            cv=5,
            scoring=scoring,
        )
        return result["test_f1_score"].mean()

    return rf_cv


# =========================
# 3. 모델 학습 함수
# =========================

def train_model():
    """
    전체 파이프라인 실행:
    - 전처리
    - Bayesian Optimization
    - 최종 RandomForest 학습
    """
    (
        X_train_over,
        y_train_over,
        test_x,
        test_y,
        scaler,
        feature_cols,
    ) = load_and_preprocess()

    rf_objective = make_rf_objective(X_train_over, y_train_over)

    optimizer = BayesianOptimization(
        f=rf_objective,
        pbounds=PBOUNDS,
        verbose=0,
        random_state=0,
    )

    optimizer.maximize(
        init_points=BO_INIT_POINTS,
        n_iter=BO_N_ITER,
    )

    best_params = optimizer.max["params"]

    rf_best = RandomForestClassifier(
        n_estimators=int(best_params["n_estimators"]),
        max_depth=int(best_params["max_depth"]),
        min_samples_split=int(best_params["min_samples_split"]),
        min_samples_leaf=int(best_params["min_samples_leaf"]),
        max_leaf_nodes=int(best_params["max_leaf_nodes"]),
        random_state=RANDOM_STATE,
    )

    rf_best.fit(X_train_over, y_train_over)

    return rf_best, scaler, feature_cols, test_x, test_y


# =========================
# 4. 모델 저장 / 로드
# =========================

def save_model_artifacts(model, scaler, feature_cols, path: str = MODEL_PATH):
    """
    모델 + 스케일러 + 피처 이름을 함께 저장
    """
    artifacts = {
        "model": model,
        "scaler": scaler,
        "feature_cols": feature_cols,
    }
    joblib.dump(artifacts, path)


def load_model_artifacts(path: str = MODEL_PATH):
    """
    저장된 모델 아티팩트 로드
    """
    artifacts = joblib.load(path)
    return artifacts["model"], artifacts["scaler"], artifacts["feature_cols"]


# =========================
# 5. 공용 예측 함수 (API에서 사용)
# =========================

def predict_from_dict(model, scaler, feature_cols, data_dict: dict):
    """
    단일 샷 데이터를 dict로 받아 예측 (0=정상, 1=비정상)
    data_dict 키는 feature_cols와 동일해야 함.
    """
    df = pd.DataFrame([data_dict], columns=feature_cols)
    X_scaled = scaler.transform(df[feature_cols])
    y_pred = model.predict(X_scaled)
    return int(y_pred[0])
