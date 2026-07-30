# API 키 발급 가이드

BugBloom Terminal에서 사용하는 모든 외부 API 키의 발급 방법, 무료 한도, 제공 데이터를 안내합니다.

---

## 목차

1. [Alpha Vantage](#alpha-vantage)
2. [Finnhub](#finnhub)
3. [NewsAPI](#newsapi)
4. [Yahoo Finance](#yahoo-finance)
5. [Google Gemini AI](#google-gemini-ai)
6. [Alpaca](#alpaca)
7. [Interactive Brokers](#interactive-brokers)
8. [한국투자증권](#한국투자증권)
9. [DART (전자공시)](#dart-전자공시)
10. [SEC EDGAR](#sec-edgar)

---

## Alpha Vantage

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 미국 주식 시세, 재무제표, 기술 지표, 환율, 암호화폐 |
| **무료 한도** | 25 요청/일, 5 요청/분 |
| **환경 변수** | `ALPHA_VANTAGE_KEY` |
| **발급 URL** | https://www.alphavantage.co/support/#api-key |

### 발급 방법

1. [Alpha Vantage](https://www.alphavantage.co/support/#api-key) 접속
2. 이름, 이메일 입력 후 "GET FREE API KEY" 클릭
3. 이메일로 받은 키를 `.env` 파일에 설정

### 참고사항

- 무료 티어는 일일 25건으로 제한이 엄격합니다
- 프리미엄 플랜: $49.99/월 (75 요청/분)
- 주요 사용: 일봉/주봉 차트 데이터, 재무제표 조회

---

## Finnhub

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 실시간 시세, 기업 뉴스, 애널리스트 추천, IPO 일정, 실적 |
| **무료 한도** | 60 API 요청/분 |
| **환경 변수** | `FINNHUB_API_KEY` |
| **발급 URL** | https://finnhub.io/register |

### 발급 방법

1. [Finnhub](https://finnhub.io/register) 접속
2. 이메일, 비밀번호 입력하여 계정 생성
3. 대시보드에서 API Key 확인
4. `.env` 파일에 설정

### 참고사항

- 무료 티어가 상당히 넉넉합니다 (60 req/min)
- WebSocket을 통한 실시간 시세도 무료 제공
- 미국 주식 중심이며, 한국 주식은 지원하지 않습니다

---

## NewsAPI

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 글로벌 뉴스 기사, 헤드라인, 키워드 검색 |
| **무료 한도** | 100 요청/일 (개발 환경 전용) |
| **환경 변수** | `NEWS_API_KEY` |
| **발급 URL** | https://newsapi.org/register |

### 발급 방법

1. [NewsAPI](https://newsapi.org/register) 접속
2. 계정 생성 (이메일 인증 필요)
3. 대시보드에서 API Key 확인
4. `.env` 파일에 설정

### 참고사항

- 무료 플랜은 개발 환경(localhost)에서만 사용 가능
- 운영 환경에서는 유료 플랜 필요 (Business: $449/월)
- 대안으로 Finnhub 뉴스 API를 활용할 수 있습니다

---

## Yahoo Finance

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 미국/글로벌 주식 시세, 차트, 재무 데이터 |
| **무료 한도** | 비공식 API - 명시적 한도 없음 (과도한 사용시 차단 가능) |
| **환경 변수** | `YAHOO_FINANCE_KEY` (비워두세요) |
| **발급 URL** | 불필요 (API 키 없이 사용) |

### 참고사항

- `yfinance` Python 라이브러리를 통해 접근
- 공식 API가 아니므로 언제든 차단될 수 있습니다
- 안정적인 서비스를 위해 Alpha Vantage/Finnhub과 병행 사용 권장
- Rate limiting을 자체적으로 구현하여 차단 방지

---

## Google Gemini AI

| 항목 | 내용 |
|------|------|
| **제공 데이터** | AI 기반 종목 분석, 뉴스 요약, 대화형 질의응답 |
| **무료 한도** | 60 요청/분, 1,500 요청/일 (Gemini 1.5 Flash) |
| **환경 변수** | `GEMINI_API_KEY` |
| **발급 URL** | https://aistudio.google.com/app/apikey |

### 발급 방법

1. [Google AI Studio](https://aistudio.google.com/app/apikey) 접속
2. Google 계정으로 로그인
3. "Create API Key" 클릭
4. 프로젝트 선택 (또는 새 프로젝트 생성)
5. 생성된 키를 `.env` 파일에 설정

### 참고사항

- 키가 없어도 애플리케이션은 정상 작동합니다
- AI 기능 없이 규칙 기반 한국어 요약으로 자동 폴백
- 상세 설정: [GEMINI_SETUP.md](GEMINI_SETUP.md) 참조

---

## Alpaca

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 미국 주식 실거래/모의 거래, 실시간 시세, 계좌 정보 |
| **무료 한도** | 무료 (거래 수수료 없음, 모의투자 무제한) |
| **환경 변수** | `ALPACA_API_KEY`, `ALPACA_SECRET_KEY`, `ALPACA_BASE_URL` |
| **발급 URL** | https://app.alpaca.markets/signup |

### 발급 방법

1. [Alpaca](https://app.alpaca.markets/signup) 접속
2. 계정 생성 (이메일 인증)
3. Paper Trading 대시보드 접속
4. API Keys 탭에서 "Generate New Key" 클릭
5. API Key와 Secret Key를 `.env` 파일에 설정

### 참고사항

- **모의투자(Paper)**: `ALPACA_BASE_URL=https://paper-api.alpaca.markets`
- **실거래(Live)**: `ALPACA_BASE_URL=https://api.alpaca.markets`
- 실거래는 미국 거주자/시민만 가능 (신원 확인 필요)
- 상세 설정: [BROKER_INTEGRATION.md](BROKER_INTEGRATION.md) 참조

---

## Interactive Brokers

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 글로벌 주식/선물/옵션/외환 거래, 실시간 시세 |
| **무료 한도** | 해당 없음 (거래 수수료 별도) |
| **환경 변수** | `IB_ACCOUNT_ID`, `IB_GATEWAY_URL` |
| **발급 URL** | https://www.interactivebrokers.com/ |

### 발급 방법

1. [Interactive Brokers](https://www.interactivebrokers.com/) 계정 개설
2. TWS (Trader Workstation) 또는 IB Gateway 설치
3. API 연결 허용 설정 (Edit > Configuration > API)
4. 클라이언트 ID 설정
5. `.env` 파일에 계정 정보 설정

### 참고사항

- IB Gateway 또는 TWS가 실행 중이어야 연결 가능
- API 연결시 별도의 API 키가 아닌 계정 인증 사용
- 모의투자 계정으로 테스트 가능
- 상세 설정: [BROKER_INTEGRATION.md](BROKER_INTEGRATION.md) 참조

---

## 한국투자증권

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 한국 주식 실시간 시세, 매매, 잔고 조회 |
| **무료 한도** | 초당 20건 (모의투자: 초당 5건) |
| **환경 변수** | `KOREA_INVEST_APP_KEY`, `KOREA_INVEST_APP_SECRET` |
| **발급 URL** | https://apiportal.koreainvestment.com/ |

### 발급 방법

1. 한국투자증권 계좌 개설 (비대면 가능)
2. [Open API 포털](https://apiportal.koreainvestment.com/) 접속
3. 회원가입 후 "API 신청" 메뉴 이동
4. App Key 및 Secret 발급
5. 모의투자 / 실거래 각각 별도 키 발급 필요
6. `.env` 파일에 설정

### 참고사항

- 한국투자증권 증권 계좌가 반드시 필요합니다
- 모의투자와 실거래의 키가 다릅니다
- 토큰 유효시간: 24시간 (자동 갱신 구현)
- 상세 설정: [BROKER_INTEGRATION.md](BROKER_INTEGRATION.md) 참조

---

## DART (전자공시)

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 한국 기업 공시, 재무제표, 사업보고서 |
| **무료 한도** | 10,000 요청/일 |
| **환경 변수** | `DART_API_KEY` |
| **발급 URL** | https://opendart.fss.or.kr/ |

### 발급 방법

1. [DART Open API](https://opendart.fss.or.kr/) 접속
2. 회원가입 (공인인증서/금융인증서 필요)
3. "인증키 신청" 메뉴에서 발급
4. 이메일로 받은 키를 `.env` 파일에 설정

### 참고사항

- 하루 10,000건으로 충분한 무료 한도
- 한국 기업의 공시 정보에 특화
- 재무제표, 대주주 변동, 임원 현황 등 조회 가능

---

## SEC EDGAR

| 항목 | 내용 |
|------|------|
| **제공 데이터** | 미국 기업 공시 (10-K, 10-Q, 8-K 등) |
| **무료 한도** | 10 요청/초 (User-Agent 필수) |
| **환경 변수** | `SEC_USER_AGENT` |
| **발급 URL** | 불필요 (User-Agent만 설정) |

### 참고사항

- API 키 불필요, User-Agent 헤더만 설정하면 됩니다
- SEC 정책상 식별 가능한 이메일 포함 필요
- 형식: `"프로젝트명 이메일@도메인.com"`
- Rate limit 초과시 IP 차단될 수 있으므로 주의

---

## 우선순위 가이드

### 필수 (기본 기능 동작에 필요)

없음 - 모든 API 키가 없어도 BugBloom Terminal은 기본적으로 동작합니다.

### 강력 권장 (핵심 기능 활성화)

1. **Alpha Vantage** 또는 **Finnhub** - 시세 데이터의 주 소스
2. **Gemini API** - AI 분석 기능 활성화

### 선택 (거래 기능)

3. **Alpaca** - 미국 주식 거래
4. **한국투자증권** - 한국 주식 거래
5. **Interactive Brokers** - 글로벌 시장 거래

### 보조

6. **NewsAPI** - 추가 뉴스 소스
7. **DART** - 한국 기업 공시
