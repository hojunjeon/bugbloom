# 브로커 연동 가이드

BugBloom Terminal에서 지원하는 각 브로커의 설정 방법과 안전 장치를 설명합니다.

---

## 목차

1. [Alpaca (미국 주식)](#alpaca-미국-주식)
2. [Interactive Brokers](#interactive-brokers)
3. [한국투자증권](#한국투자증권)
4. [안전 장치](#안전-장치)
5. [주문 플로우](#주문-플로우)

---

## Alpaca (미국 주식)

### 개요

| 항목 | 내용 |
|------|------|
| 지원 시장 | 미국 주식 (NYSE, NASDAQ) |
| 수수료 | 무료 |
| 모의투자 | 지원 (Paper Trading) |
| 최소 예치금 | 없음 (Paper), $0 (Live) |

### 계정 설정

#### 1단계: 계정 생성

1. [Alpaca](https://app.alpaca.markets/signup) 접속
2. 이메일, 비밀번호로 회원가입
3. 이메일 인증 완료

#### 2단계: Paper Trading API 키 발급

1. 로그인 후 좌측 메뉴에서 "Paper Trading" 선택
2. "Your API Keys" 섹션으로 이동
3. "Generate New Key" 클릭
4. **API Key ID**와 **Secret Key**를 안전한 곳에 저장
   (Secret Key는 한 번만 표시됩니다)

#### 3단계: 환경 변수 설정

```env
# .env 파일
ALPACA_API_KEY=PK1234567890ABCDEFGH
ALPACA_SECRET_KEY=abcdefghijklmnopqrstuvwxyz1234567890
ALPACA_BASE_URL=https://paper-api.alpaca.markets
```

### 모의투자에서 실거래로 전환

> 실거래로 전환하기 전에 충분한 모의투자 경험을 쌓을 것을 강력히 권장합니다.

1. Alpaca 대시보드에서 "Live Trading" 선택
2. 신원 확인 절차 완료 (미국 거주자/시민만 가능)
3. Live Trading용 별도 API Key 발급
4. 환경 변수 변경:

```env
ALPACA_BASE_URL=https://api.alpaca.markets
```

### 지원 주문 유형

| 주문 유형 | 설명 |
|-----------|------|
| Market | 시장가 주문 |
| Limit | 지정가 주문 |
| Stop | 스탑 주문 |
| Stop Limit | 스탑 리밋 주문 |
| Trailing Stop | 트레일링 스탑 |

---

## Interactive Brokers

### 개요

| 항목 | 내용 |
|------|------|
| 지원 시장 | 글로벌 (150+ 시장) |
| 수수료 | 시장별 상이 |
| 모의투자 | 지원 (Paper Account) |
| 최소 예치금 | 없음 |

### 사전 요구사항

Interactive Brokers 연동에는 다음 중 하나가 필요합니다:

- **TWS (Trader Workstation)**: 전체 기능 트레이딩 플랫폼
- **IB Gateway**: 경량 API 전용 게이트웨이

### 설정 방법

#### 1단계: IB 계정 개설

1. [Interactive Brokers](https://www.interactivebrokers.com/) 접속
2. 계정 유형 선택 (Individual/Joint)
3. 신원 확인 및 계좌 개설

#### 2단계: IB Gateway 설치

1. [IB Gateway 다운로드](https://www.interactivebrokers.com/en/trading/ibgateway-stable.php)
2. 설치 후 실행
3. 로그인 (IB 계정 사용)

#### 3단계: API 연결 설정

IB Gateway 또는 TWS에서:

1. **Edit > Configuration > API > Settings**
2. "Enable ActiveX and Socket Clients" 체크
3. "Socket Port" 확인 (기본: 4001/Live, 4002/Paper)
4. "Trusted IPs"에 백엔드 서버 IP 추가

#### 4단계: 환경 변수 설정

```env
# .env 파일
IB_ACCOUNT_ID=U1234567
IB_GATEWAY_URL=https://localhost:5000
```

### 주의사항

- IB Gateway/TWS가 **실행 중이어야** 연결 가능
- 주말에는 자동 재시작이 필요할 수 있음
- 보안을 위해 127.0.0.1만 허용 권장
- 자동 로그아웃 시간 설정 확인 필요

---

## 한국투자증권

### 개요

| 항목 | 내용 |
|------|------|
| 지원 시장 | 한국 (KOSPI, KOSDAQ) |
| 수수료 | 증권사 수수료 정책 적용 |
| 모의투자 | 지원 (별도 키 발급) |
| 필수 요건 | 한국투자증권 계좌 필요 |

### 설정 방법

#### 1단계: 계좌 개설

1. [한국투자증권](https://www.koreainvestment.com/) 방문
2. 비대면 계좌 개설 (신분증, 인증서 필요)
3. 계좌 개설 완료 (1-2 영업일 소요)

#### 2단계: Open API 신청

1. [API 포털](https://apiportal.koreainvestment.com/) 접속
2. 회원가입 (증권 계좌와 별도)
3. "API 신청" 메뉴 이동
4. 서비스 약관 동의

#### 3단계: App Key 발급

1. "앱 관리" 메뉴에서 "신규 앱 생성"
2. 앱 이름: "BugBloom Terminal"
3. **App Key**와 **App Secret** 발급

#### 4단계: 모의투자 설정

1. "모의투자" 메뉴에서 별도 모의 계좌 생성
2. 모의투자용 App Key 별도 발급
3. 초기 모의투자 자금: 1억원 자동 지급

#### 5단계: 환경 변수 설정

```env
# .env 파일 (모의투자)
KOREA_INVEST_APP_KEY=PSxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
KOREA_INVEST_APP_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 토큰 관리

한국투자증권 API는 OAuth2 방식의 토큰을 사용합니다:

- **Access Token 유효시간**: 24시간
- 자동 갱신: BugBloom에서 자동 처리
- 토큰 재발급 한도: 하루 최대 100회

### 지원 기능

| 기능 | 모의투자 | 실거래 |
|------|---------|--------|
| 현재가 조회 | O | O |
| 호가 조회 | O | O |
| 매수 주문 | O | O |
| 매도 주문 | O | O |
| 잔고 조회 | O | O |
| 주문 내역 | O | O |
| 일봉/분봉 | O | O |

---

## 안전 장치

### 주문 실행 전 검증

모든 주문은 실행 전 다음 검증을 거칩니다:

```
주문 요청
    │
    ├── 1. 종목 유효성 검사 (존재하는 종목인가?)
    ├── 2. 수량 검증 (0 이하 또는 비정상 수량?)
    ├── 3. 가격 검증 (현재가 대비 ±30% 이내?)
    ├── 4. 잔고 확인 (매수 가능 금액 충분?)
    ├── 5. 일일 한도 확인 (최대 거래 금액 초과?)
    │
    ▼ (모든 검증 통과)
브로커 API 호출
```

### 일일 거래 한도

| 설정 | 기본값 | 변경 가능 |
|------|--------|-----------|
| 단일 주문 최대 금액 | 1,000만원 | O (설정) |
| 일일 최대 거래 금액 | 5,000만원 | O (설정) |
| 일일 최대 주문 횟수 | 50회 | O (설정) |

### 확인 대화상자

실거래(Live Trading) 환경에서는:

- 모든 주문 전 확인 대화상자 표시
- 대량 주문시 추가 확인 요청
- 시장가 주문에 대한 경고 표시

### 비상 정지

- 대시보드에서 "Emergency Stop" 버튼으로 모든 미체결 주문 일괄 취소
- 설정에서 자동 손절 비율 설정 가능
- API 연결 끊김시 알림 및 대기

---

## 주문 플로우

### 정상 주문 흐름

```
[사용자]            [BugBloom]           [브로커]
   │                    │                    │
   │── 주문 입력 ──────>│                    │
   │                    │── 검증 ──────────>│  (내부)
   │                    │<─ 검증 통과 ──────│
   │<─ 확인 대화상자 ──│                    │
   │── 확인 ──────────>│                    │
   │                    │── 주문 전송 ─────>│
   │                    │<─ 접수 확인 ──────│
   │<─ 접수 알림 ──────│                    │
   │                    │                    │── (체결)
   │                    │<─ 체결 통보 ──────│
   │<─ 체결 알림 ──────│                    │
   │                    │── DB 업데이트 ───>│  (내부)
```

### 에러 처리

| 에러 유형 | 처리 방법 |
|-----------|-----------|
| 잔고 부족 | 사용자에게 즉시 알림 |
| 시장 마감 | 주문 거부 + 안내 메시지 |
| 브로커 연결 끊김 | 재연결 시도 (3회) + 알림 |
| 주문 한도 초과 | 주문 거부 + 한도 안내 |
| 종목 거래 정지 | 주문 거부 + 사유 안내 |
