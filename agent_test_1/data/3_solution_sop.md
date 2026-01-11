# 14개 변수 최적화를 위한 가생산 조치 가이드 (Start-up SOP)

## [SOP-01] 속도 및 압력 변수 정상화
**대상 변수**: `Velocity_1`, `Velocity_2`, `Velocity_3`, `High_Velocity`, `Cylinder_Pressure`

1. **유압 웜업 수행**:
   - [cite_start]펌프를 켜고 10~20분간 공회전시켜 유압유 온도를 올리십시오 [cite: 1874-1875].
   - `Cylinder_Pressure`가 안정될 때까지 펌프 사이클링을 수행하십시오.
2. **속도 밸브 단계적 개방**:
   - 첫 샷은 `High_Velocity` 밸브를 50%만 개방하여 충격을 방지하십시오.
   - [cite_start]금형 온도가 오르면 점진적으로 밸브를 열어 목표 속도에 맞추십시오 [cite: 1898-1900].

## [SOP-02] 형체력 및 사이클 관리
**대상 변수**: `Clamping_Force`, `Cycle_Time`

1. **형체력 모니터링**:
   - 금형이 예열됨에 따라 `Clamping_Force`가 상승합니다. 
   - [cite_start]만약 타이바 부하가 너무 높아지면, 타이바 너트를 풀어(Adjust Nuts) 형체력을 조절하십시오 [cite: 810-812].
2. **사이클 타임 단축**:
   - 공정이 안정화되면 `Cycle_Time`을 줄이기 위해 수동 검사 빈도를 줄이고 자동 운전으로 전환하십시오.

## [SOP-03] 스프레이 및 기타 설정
**대상 변수**: `Spray_Time`, `Spray_1_Time`, `Spray_2_Time`, `Biscuit_Thickness`

1. **이형제 과도포 (Heavy Spray)**:
   - [cite_start]가생산 초기 5~10샷 동안은 `Spray_Time`을 평소보다 길게 설정하여 금형 표면을 코팅하십시오[cite: 1943].
   - 특히 `Spray_1_Time`(고정측), `Spray_2_Time`(이동측) 모두 충분히 분사되는지 노즐을 확인하십시오.
2. **급탕량 점검**:
   - `Biscuit_Thickness`가 목표치(예: 20~25mm)에 오도록 급탕(Ladle) 설정을 확인하십시오. [cite_start]비스켓이 너무 얇으면 가압이 제대로 안 됩니다[cite: 1884].