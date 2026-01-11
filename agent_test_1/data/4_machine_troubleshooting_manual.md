# 다이캐스팅 설비 고장 진단 및 조치 매뉴얼 (Troubleshooting Guide)
**[출처]**: Detailed common faults and analysis of die casting machine & Step-by-Step Guide

## 1. 사출 및 압력 관련 문제 (Injection & Pressure Issues)
**관련 변수**: `Cylinder_Pressure`, `Casting_Pressure`, `Velocity_1~3`

### [Fault 14] 사출이 약함 (Injection is weak)
- **현상**: 2단(고속) 사출 신호는 있으나 실제 사출 힘이 부족함.
- **조치 사항 (Action)**:
  1. [cite_start]**질소 압력 확인**: 고속 사출 어큐뮬레이터(Fast injection accumulator)의 질소(N2) 압력이 규정 범위 내인지 확인하십시오[cite: 2544].
  2. **밸브 개방 확인**: 2속 유량 조절 밸브(Second speed flow valve)가 정상적으로 열리는지 점검하십시오.
  3. **압력 설정**: 사출 압력 설정값(Injection pressure setting)이 너무 작게 되어있지 않은지 확인하십시오.

### [Fault 3] 전체 압력 없음 (No Total Pressure)
- **현상**: 펌프 가동 후 압력 버튼을 눌러도 압력이 형성되지 않음.
- **조치 사항 (Action)**:
  1. [cite_start]**전류 확인**: 압력 비례 밸브(Proportional pressure valve) 코일에 전류가 흐르는지 전류계를 확인하십시오[cite: 2539].
  2. **밸브 점검**: 릴리프 밸브(Overflow valve)가 고착되었거나, 차단 밸브(Shut-off valve)가 닫혀있는지 확인하십시오.

### [Fault 15] 사출 중 압력 급강하 (Pressure Drop during Injection)
- **현상**: 사출 중 펀치 압력이 급격히 떨어짐.
- **조치 사항 (Action)**:
  1. [cite_start]**내부 누유**: 사출 실린더(Injection cylinder) 또는 카트리지 밸브의 내부 누유(Internal leakage)를 점검하십시오[cite: 2546].
  2. **질소 부족**: 어큐뮬레이터의 질소 압력이 부족하거나 없는지 확인하십시오.

## 2. 형체 및 금형 관련 문제 (Clamping Issues)
**관련 변수**: `Clamping_Force`

### [Fault 7] 형체 잠금 불가 (No Mold Locking)
- **현상**: 안전문을 닫고 형체 버튼을 눌러도 락(Lock)이 걸리지 않음.
- **조치 사항 (Action)**:
  1. [cite_start]**이젝터 후진 확인**: 이젝터 핀(Thimble)이 완전히 후진하지 않으면 금형이 잠기지 않습니다[cite: 2548].
  2. **신호 확인**: 14-way 증폭 보드(Amplifier board)의 입출력 조명이 동시에 켜지는지 확인하십시오.

## 3. 온도 및 알람 (Temperature & Alarms)
**관련 변수**: `Die_Temperature`, `Oil_Temperature`

### [Fault 20] 유압유 온도 과열 (Oil Temperature Too High)
- [cite_start]**현상**: 유압유 온도가 정상 범위(15~55℃)를 초과함[cite: 2546].
- **조치 사항 (Action)**:
  1. **냉각수**: 쿨러(Cooler)로 들어가는 냉각수 유입량이 부족한지 확인하십시오.
  2. **오염 제거**: 쿨러 내부에 먼지나 이물질(Dirt)이 너무 많은지 확인하고 청소하십시오.