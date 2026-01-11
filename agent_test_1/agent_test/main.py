# main.py
"""
다이캐스팅 예지보전 RandomForest 학습 실행 스크립트
"""

from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

from ml_model import train_model, save_model_artifacts
from config import MODEL_PATH


def main():
    model, scaler, feature_cols, test_x, test_y = train_model()

    # 테스트셋 성능 평가
    y_pred = model.predict(test_x)

    acc = accuracy_score(test_y, y_pred)
    prec = precision_score(test_y, y_pred)
    rec = recall_score(test_y, y_pred)
    f1 = f1_score(test_y, y_pred)
    cm = confusion_matrix(test_y, y_pred)

    print("\n====== ✅ 테스트 성능 ======")
    print(f"Accuracy : {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall   : {rec:.4f}")
    print(f"F1-score : {f1:.4f}")
    print("Confusion Matrix:\n", cm)

    # 모델 저장
    save_model_artifacts(model, scaler, feature_cols, MODEL_PATH)
    print(f"\n✅ 모델 저장 완료: {MODEL_PATH}")


if __name__ == "__main__":
    main()
