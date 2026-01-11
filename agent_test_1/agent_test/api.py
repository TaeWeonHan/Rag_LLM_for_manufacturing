# api.py
"""
FastAPI 기반 다이캐스팅 예지보전 실시간 예측 API

실행:
    uvicorn api:app --reload
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Literal
from fastapi.responses import RedirectResponse
from config import *

from ml_model import load_model_artifacts, predict_from_dict

import pandas as pd
import shap
from typing import List

app = FastAPI(
    title="Die Casting Predictive Maintenance API",
    description="가이드북 기반 RandomForest 예지보전 모델 실시간 예측 API",
    version="1.0.0",
)

# 서버 시작 시 모델 로드
model, scaler, feature_cols = load_model_artifacts()

# SHAP TreeExplainer (RandomForest 전용)
explainer = shap.TreeExplainer(model)

# ==========
# 요청 스키마
# ==========

class ShotData(BaseModel):
    Velocity_1: float
    Velocity_2: float
    Velocity_3: float
    High_Velocity: float
    Cylinder_Pressure: float
    Rapid_Rise_Time: float
    Biscuit_Thickness: float
    Clamping_Force: float
    Cycle_Time: float
    Pressure_Rise_Time: float
    Casting_Pressure: float
    Spray_Time: float
    Spray_1_Time: float
    Spray_2_Time: float


# ==========
# 응답 스키마
# ==========

class PredictionResponse(BaseModel):
    predicted_label: int  # 0=정상, 1=비정상
    status: Literal["NORMAL", "ABNORMAL"]
    message: str

class FeatureContribution(BaseModel):
    name: str
    value: float       # 실제 입력 값 (원본 값)
    shap_value: float  # 비정상(1) 쪽으로 밀어준 정도 (+면 비정상 쪽, -면 정상 쪽)

class PredictionExplainResponse(PredictionResponse):
    top_features: List[FeatureContribution]

# ==========
# 헬스체크
# ==========

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/", include_in_schema=False)
def root():
    # 접속하면 바로 /docs 로 리다이렉트
    return RedirectResponse(url="/docs")

# ==========
# 단일 샷 예측 엔드포인트
# ==========

@app.post("/predict", response_model=PredictionResponse)
def predict_shot(data: ShotData):
    # Pydantic 모델 → dict
    data_dict = data.dict()

    # feature_cols 순서에 맞게 매핑 (혹시 순서 차이 방지)
    ordered_dict = {col: data_dict[col] for col in feature_cols}

    label = predict_from_dict(model, scaler, feature_cols, ordered_dict)

    status = "NORMAL" if label == 0 else "ABNORMAL"
    msg = "설비 상태: 정상(0)" if label == 0 else "설비 상태: 비정상/예열(1)로 판단됩니다."

    return PredictionResponse(
        predicted_label=label,
        status=status,
        message=msg,
    )

@app.post("/predict_explain", response_model=PredictionExplainResponse)
def predict_shot_explain(data: ShotData):
    # 1) Pydantic → dict
    data_dict = data.dict()

    # 2) feature_cols 순서대로 정렬
    ordered_dict = {col: data_dict[col] for col in feature_cols}

    # 3) DataFrame 만들기 (원본 값)
    df = pd.DataFrame([ordered_dict], columns=feature_cols)

    # 4) 스케일링 (모델이 보는 입력)
    X_scaled = scaler.transform(df[feature_cols])
    X_scaled_df = pd.DataFrame(X_scaled, columns=feature_cols)
    label = int(model.predict(X_scaled_df)[0])

    # 6) SHAP 값 계산 (출력 구조 완전 대응)
    shap_values = explainer.shap_values(X_scaled)

    # ✅ Case 1: list[class0, class1]
    if isinstance(shap_values, list):
        shap_for_instance = shap_values[1][0]

    # ✅ Case 3: (n_samples, n_features, n_classes)
    elif len(shap_values.shape) == 3:
        shap_for_instance = shap_values[0, :, 1]

    # ✅ Case 2: (n_samples, n_features)
    else:
        shap_for_instance = shap_values[0]

    # 7) 절대값 기준으로 기여도 큰 순서로 정렬
    abs_shap = [abs(v) for v in shap_for_instance]
    sorted_idx = sorted(
        range(len(feature_cols)),
        key=lambda i: abs_shap[i],
        reverse=True,
    )

    top_k = TOP_K  # 상위 5개만 보고 싶다던가
    top_features = []
    for i in sorted_idx[:top_k]:
        fname = feature_cols[i]
        fval = float(df[fname].iloc[0])          # 실제 입력 값 (원본)
        sval = float(shap_for_instance[i])       # SHAP 값
        top_features.append(
            FeatureContribution(
                name=fname,
                value=fval,
                shap_value=sval,
            )
        )

    status = "NORMAL" if label == 0 else "ABNORMAL"
    msg = "설비 상태: 정상(0)" if label == 0 else "설비 상태: 비정상/예열(1)로 판단됩니다."

    return PredictionExplainResponse(
        predicted_label=label,
        status=status,
        message=msg,
        top_features=top_features,
    )


# 파일 맨 아래쪽에 추가
if __name__ == "__main__":
    import uvicorn

    # 현재 파일(api.py) 안의 app 객체를 사용해서 서버 실행
    uvicorn.run("api:app", host="127.0.0.1", port=8000)