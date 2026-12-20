# JW Dual Quant V4 전략 로직 명세서

> **구현 파일**: [generate_quantum_dashboard.py](file:///Users/ajw227/Documents/backtest/jw_soxl/generate_quantum_dashboard.py) · [orders.html](file:///Users/ajw227/Documents/backtest/jw_soxl/orders.html) · [fetch_latest_soxl.py](file:///Users/ajw227/Documents/backtest/jw_soxl/fetch_latest_soxl.py)  
> **핵심 컨셉**: 장기 **TQQQ 코어·유휴현금 파킹** + 단기 **SOXL 복합 분할 그리드 & 5일선 리버스** + **섀넌 크로스 환전**

---

## 1. 주요 파라미터

| 구분 | 상승장 / 일반 (`!isBear`) | 하락장 (`isBear`) | 비고 |
| :--- | :---: | :---: | :--- |
| **TQQQ 코어 기본 비중** | `60%` (`bullTqqq`) | `5%` (`bearTqqq`) | TQQQ `MID` 보유 중 `30%` |
| **TQQQ 유휴현금 파킹 상한** | `90%` (`parkCap`) | - | TQQQ 상승장(`tBull`)일 때 `90% - SOXL비중`까지 파킹 (최소 `10%` 현금 버퍼 유지) |
| **SOXL 모멘텀 코어** | `25%` (`momSoxlCore`) | `0%` | SOXL이 TQQQ보다 200일 이격도 `+8%` 이상 강할 때 |
| **SOXL 그리드 한도** | `55%` (`bullGridCap`) | `65%` (`bearGridCap`) | 시가평가 완화: `min(매입원금, 평가금 × 1.2)` |
| **SOXL 그리드 분할 수** | `16분할` (`bullSplit`) | `28분할` (`bearSplit`) | 신규 사이클 시작 시 확정 |
| **SOXL 목표 익절률** | `+24%` (`bullTarget`) | `+20%` (`bearTarget`) | 사이클 전량 익절 목표 |

---

## 2. 시장 국면(Regime) 판별 (2거래일 연속 확정)

- **SOXL 국면 (`smoothRegime`)**
  - `BULL`: `close >= SMA200` **AND** `close >= SMA50` (2일 연속 시 확정)
  - `BEAR`: `close < SMA200 × 0.95` (2일 연속 시 확정)
  - `MID`: 위 두 조건 외 중립 구간
- **TQQQ 국면 (`tRegime`)**
  - `BULL`: `tClose >= tSMA200` **AND** `tClose >= tSMA50` (2일 연속 시 확정)
  - `BEAR`: `tClose < tSMA200 × 0.98` (2일 연속 시 확정)
  - `MID`: 위 두 조건 외 중립 구간

---

## 3. 일일 실행 순서 (매 거래일 종가 기준)

### ① SOXL 모멘텀 코어 (`SOXL코어`)
- **목표 비중**: `isBull && (disp200 > tDisp × 1.08)`이면 **`25%`**, 아니면 `0%` (`disp200 >= 1.50` 과열 시 목표 `0.70배` 감축)
- **리밸런싱 (`±20%` 밴드)**:
  - 매수: `목표가치 > 현재가치 × 1.20` → 1일 최대 `총자산 × 8%` 매수
  - 매도: `목표가치 < 현재가치 × 0.80` → 목표 `0%`이고 잔액 `총자산 × 4%` 미만이면 **전량 일괄 정리**, 그 외에는 최대 `40%~50%`씩 분할 축소

### ② SOXL 그리드 & 리버스 모드 (`GRID`)
- **가용 그리드 현금**:
  - `liquidPool = 현금 + (TQQQ 평가금 × 50%)`
  - `effGridUsed = min(그리드 매입원금, 그리드 평가금 × 1.2)`
  - `availGridCash = max(0, min(liquidPool, maxGridCap - effGridUsed))`
  - 현금이 부족하면 `ensureCashForGrid()`가 **당일 `TQQQ`를 매도**해 현금을 확보하고, **`SOXL`은 익일(`T+1`)** 확보된 현금으로 매수 (실전 `LOC` 동시 예약 거부 방지)
- **리버스 탈출 체크 (당일 매매 전 우선 판정)**:
  - `reverseMode && !reverseFirstDay && (gridQty === 0 || close >= gridAvgPrice)` → 리버스 즉시 해제 후 **당일 일반 익절/매도 로직 바로 평가**
- **일반 모드 (`!reverseMode`)**:
  - **신규 1회차 (`gridQty === 0`)**: 현재 국면에 맞춰 `16분할/+24%` 또는 `28분할/+20%`로 `gridSeed / splits` 1회 매수
  - **목표 익절 (`close >= 평단 × (1 + targetPct/100)`)**: 전량 매도 후 사이클 완료, `gridSeed` 복리 재계산
  - **별률 쿼터 매도 (`close >= priceStar`)**: `starPct = targetPct × (1 - 2T / splits)` 기준으로 보유량의 **`25%`** 선제 매도
  - **분할 매수**: `dynUnit = min(availGridCash, max(gridUnit, availGridCash / max(1, splits - T)))`
    - 전반 (`T < splits / 2`): `평단 이하` 50% + `별률 이하` 50% 분할 LOC 매수
    - 후반 (`T >= splits / 2`): `별률 이하` 100% LOC 매수
  - **리버스 전환**: 잔여 회차 `splits - T <= 1.0` 또는 `availGridCash < 주가` 시 리버스 모드 진입
- **리버스 모드 (`reverseMode`)**:
  - 진입 첫날(`reverseFirstDay`): 맹목 손절 없이 플래그만 해제
  - `close > 5일선`: 보유량의 **`1/12`(하락장) 또는 `1/10`(일반장)** 방어 매도
  - `close <= 5일선`: `min(availGridCash, max(현금, liquidPool) / 4)` 쿼터 매수

### ③ TQQQ 코어 / 유휴현금 파킹 (`TQQQ`) — 그리드 이후 실행
- **목표 비중 (`postTqqqRatio`)**:
  - `tBull`: `max(0.60 - tgtSoxlCoreRatio, 0.95 - SOXL비중)`
  - `MID` (보유 시): `0.30`
  - `tBear`: `0.05`
  - 과열 익절: `tDisp >= 1.50` 시 목표 비중 `0.75배` 축소
- **리밸런싱 (`±10%` 밴드)**:
  - 매수: 당일 `섀넌 크로스 환전` 매도가 없었고 `목표 > 현재 × 1.10`이면 1일 최대 `총자산 × 10%` 매수
  - 매도: `목표 < 현재 × 0.90`이면 최대 `40%` 분할 현금화 (**단, 대바닥 과매도 `tBear && tDisp < 0.75` 시 `15%` 최소 보호선 초과분만 매도**)

---

## 4. 실전 주문표 ([orders.html](file:///Users/ajw227/Documents/backtest/jw_soxl/orders.html)) 적용 규칙

- **입력 분리 & 환율 연동**: `SOXL`(수량·평단·현재가) / `TQQQ`(수량·현재가) / `현금`(달러 + 미환전 원화 ÷ 실시간 `KRW=X` 환율)
- **국면 자동 전환 (2일 연속 확정)**: 수동 토글 없이 전일·금일 종가 모두 `SOXL < 200일선 × 0.95`일 때 하락장 확정 (`1일차`는 경계 안내)
- **레버리지 주의 배지**: `SOXL + TQQQ` 합산 비중이 `80%` 초과 시 하단 안내에 주의 배지 표시
- **중간 진입 보호**: TQQQ 과매도 바닥(`tDisp < 0.75`)에서도 `15%` 최소 보호선 초과분은 현금화 매도 허용, TQQQ `0주`일 때도 목표 `5%` 정찰병 매수 표시
- **실전 주문 편의**:
  - 목표 익절가가 현재가 대비 **`+100%` 초과** 시 주문 카드 생략 후 하단 안내로 이동
  - `TQQQ 파킹` 매수·매도는 종가 체결용 **`±15%` LOC (또는 MOC)** 가격 명시
- **매수·매도 가격 중첩 구간 발생 시** 자전거래 방지 상계(Net) 가이드 표시
- **매수·매도가 필요 없는 유지/대기 항목**은 주문 카드에서 빼고 하단 안내 박스로 분리

---

## 5. 버블가속 자동 방어 (무기록 · 백테스트/주문표 100% 동일)

- **발동 조건** (전체 거래일 중 약 `21%` 발동):
  - `SOXL`: `BULL && disp200 >= 1.40 && SMA50 20일 상승률 >= 10%` **또는** `TQQQ`: `tBULL && tDisp >= 1.40`
- **자동 동작** (수동 금고·매매일지 불필요):
  - `TQQQ` 유휴현금 파킹 상한: **`90% → 70%`** 자동 축소 (최소 `30%` 현금 확보)
  - `SOXL` 모멘텀 코어 목표 비중: **`25% → 15%`** 자동 축소
  - 발동 해제 시(`SOXL` 하락장·조정장 등) 다시 **`90% / 25%`**로 자동 복귀
