import time
import requests
import random

API_URL = "http://127.0.0.1:8000/predict_explain"

def read_sensor():
    """
    실제 현장에서는 여기서 PLC/OPC-UA/시리얼 등에서 데이터 읽어옴.
    지금은 랜덤값으로 센서 흉내만 냄.
    """
    return {
        "Velocity_1": random.uniform(0.1, 0.3),
        "Velocity_2": random.uniform(0.1, 0.3),
        "Velocity_3": random.uniform(0.1, 0.3),
        "High_Velocity": random.uniform(1.5, 3.0),
        "Cylinder_Pressure": random.uniform(150, 250),
        "Rapid_Rise_Time": random.uniform(0.005, 0.02),
        "Biscuit_Thickness": random.uniform(10, 20),
        "Clamping_Force": random.uniform(200, 400),
        "Cycle_Time": random.uniform(18, 30),
        "Pressure_Rise_Time": random.uniform(0.02, 0.08),
        "Casting_Pressure": random.uniform(700, 1100),
        "Spray_Time": random.uniform(3, 7),
        "Spray_1_Time": random.uniform(1, 3),
        "Spray_2_Time": random.uniform(1, 3),
    }

def main():
    while True:
        payload = read_sensor()
        try:
            resp = requests.post(API_URL, json=payload, timeout=1.0)
            resp.raise_for_status()
            result = resp.json()
            print("예측 결과:", result)
        except Exception as e:
            print("API 호출 실패:", e)

        time.sleep(2)  # 2초마다 한 번씩 호출 (cycle time에 맞게 조정)

if __name__ == "__main__":
    main()