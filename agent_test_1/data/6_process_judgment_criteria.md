# 공정 단계 해석 가이드 (Detection Result Interpretation)

본 문서는 Detection Agent(Python Model)가 판정한 결과(Normal/Trial)를 사용자가 질문했을 때, 그 **판단 근거**를 설명하는 방법을 정의합니다.

## 1. '정상 진입 시점' 판단 방법
**질문 예시:** "정상 상태에 처음 진입한 시점은?"
**분석 방법:**
1. 제공된 [Detection 이력 데이터]에서 상태(Prediction) 값이 'Trial'에서 **'Normal'로 바뀌는 첫 번째 순간**을 찾으세요.
2. 그 시간이 바로 진입 시점입니다.
3. **판단 원인(Reasoning):** Detection Agent가 'Normal'로 판정한 이유는, 해당 시점의 데이터가 `5_standard_process_guidelines.md`의 표준 범위(비스켓 두께 20~25mm 등)에 진입하여 안정화되었기 때문입니다.

## 2. '가생산(Trial)' 판단 원인 매핑
**질문 예시:** "가생산 단계로 판단된 원인은?"
Detection Agent가 특정 시점을 'Trial'로 분류했다면, 그 이유는 아래 **이상 패턴** 중 하나에 해당합니다. 데이터 수치를 보고 매칭하여 설명하세요.

- **패턴 A (형체력 저하)**: `Clamping_Force`가 급격히 낮아짐.
  - **해석**: "금형 온도 저하(Cold Die)로 인한 수축 발생."
- **패턴 B (압력 불안정)**: `Cylinder_Pressure`가 흔들리거나 낮음.
  - **해석**: "유압유 예열 부족(Cold Fluid) 또는 펌프 부하."
- **패턴 C (사이클 지연)**: `Cycle_Time`이 평소보다 김.
  - **해석**: "공정 불안정으로 인한 작업 지연 또는 수동 조작 개입."