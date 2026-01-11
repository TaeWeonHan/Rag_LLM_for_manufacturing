# 14개 변수 기반 가생산(Warm-up) 상태 진단 DB

## 1. 진단: 가생산 상태 (Warm-up Phase)
**[감지 패턴]**:
- `Velocity_1`, `Velocity_2`, `Velocity_3`, `High_Velocity`: 설정값 대비 낮음.
- `Clamping_Force`: 정상 범위 하한선 혹은 미만.
- `Cylinder_Pressure`: 불안정하거나 낮음.
- `Cycle_Time`: 매우 김.

**[상세 원인 분석]**:
1. **차가운 금형 (Cold Die)**:
   - 현재 `Clamping_Force`가 낮은 이유는 금형이 아직 열팽창(Thermal Expansion)을 하지 않았기 때문입니다. [cite_start]금형이 차가우면 두께가 얇아져 타이바에 걸리는 부하가 줄어듭니다 [cite: 810-812].
2. **유압유 예열 부족 (Cold Hydraulic Fluid)**:
   - [cite_start]`Cylinder_Pressure`와 `Rapid_Rise_Time`이 비정상인 이유는 유압유 온도가 아직 작동 온도(약 38°C)에 도달하지 않아 점도가 높기 때문일 수 있습니다[cite: 1853].
3. **안전 모드 운전 (Safety Restriction)**:
   - [cite_start]`High_Velocity`가 낮은 것은 고장이 아니라, 초기 샷의 비산(Spitting) 방지를 위해 밸브를 부분적으로만 개방(Partially Open)했기 때문입니다 [cite: 1898-1899].

## 2. 진단: 초기 샷 불량 위험 (Start-up Defects)
**[감지 패턴]**:
- `Spray_Time`, `Spray_1_Time`, `Spray_2_Time`이 너무 짧음.
- `Biscuit_Thickness`가 얇음.

**[상세 원인 분석]**:
1. **윤활 부족 (Insufficient Lube)**:
   - 가생산 초기에는 `Spray_Time`을 늘려 이형제를 충분히 도포해야 합니다. [cite_start]그렇지 않으면 솔더링(Soldering)이나 이젝터 핀 자국이 발생할 수 있습니다[cite: 1943].
2. **급탕량 부족 (Poor Ladling)**:
   - [cite_start]`Biscuit_Thickness`가 얇은 것은 콜드 챔버에 주입된 용탕량이 부족함을 의미하며, 이는 미성형(Lack of Fill)의 직접적 원인이 됩니다 [cite: 2219-2223].