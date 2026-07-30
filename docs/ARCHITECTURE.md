# 시스템 아키텍처

BugBloom Terminal의 전체 시스템 구조, 데이터 흐름, API 설계를 설명합니다.

---

## 목차

1. [전체 아키텍처](#전체-아키텍처)
2. [컴포넌트 다이어그램](#컴포넌트-다이어그램)
3. [데이터 흐름](#데이터-흐름)
4. [API 설계](#api-설계)
5. [WebSocket 프로토콜](#websocket-프로토콜)
6. [상태 관리](#상태-관리)
7. [캐싱 전략](#캐싱-전략)
8. [데이터베이스 설계](#데이터베이스-설계)

---

## 전체 아키텍처

BugBloom Terminal은 클라이언트-서버 아키텍처를 기반으로 하며, 실시간 데이터 전달을 위한 WebSocket 레이어를 포함합니다.

```
┌─────────────────────────────────────────────────────────────────┐
│                         인터넷                                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                   ┌────────┴────────┐
                   │  Nginx (L7 LB)  │
                   │  - SSL 종료      │
                   │  - Rate Limit   │
                   │  - 정적 캐시     │
                   └───┬─────────┬───┘
                       │         │
            ┌──────────┘         └──────────┐
            ▼                               ▼
┌───────────────────┐            ┌───────────────────┐
│  Frontend (3000)  │            │  Backend (8000)   │
│  Next.js 14       │            │  FastAPI          │
│  - SSR/CSR        │            │  - REST API       │
│  - React 18       │            │  - WebSocket      │
│  - Tailwind CSS   │            │  - 비동기 처리     │
└───────────────────┘            └───┬──────────┬────┘
                                     │          │
                          ┌──────────┘          └──────────┐
                          ▼                                ▼
               ┌───────────────────┐            ┌───────────────────┐
               │  PostgreSQL 15    │            │    Redis 7        │
               │  - 사용자 데이터   │            │  - 캐시           │
               │  - 설정 저장       │            │  - Rate Limit    │
               │  - 주문 이력       │            │  - 세션 저장      │
               └───────────────────┘            └───────────────────┘
```

---

## 컴포넌트 다이어그램

### 프론트엔드 컴포넌트 구조

```
src/
├── app/                    # Next.js App Router
│   ├── layout.tsx         # 루트 레이아웃 (다크 테마)
│   ├── page.tsx           # 메인 터미널 페이지
│   └── login/             # 로그인 페이지
├── components/
│   ├── terminal/          # 터미널 전용 컴포넌트
│   │   ├── TerminalLayout.tsx    # 그리드 레이아웃 관리
│   │   ├── MarketOverview.tsx    # 시장 개요 패널
│   │   ├── StockChart.tsx        # 주가 차트
│   │   ├── OrderBook.tsx         # 호가창
│   │   ├── NewsFeed.tsx          # 뉴스 피드
│   │   ├── Portfolio.tsx         # 포트폴리오
│   │   ├── Watchlist.tsx         # 관심 종목
│   │   ├── AIAssistant.tsx       # AI 분석
│   │   └── OptionsChain.tsx      # 옵션 체인
│   └── ui/                # 공용 UI 컴포넌트
│       ├── Header.tsx
│       ├── CommandBar.tsx
│       └── StatusBar.tsx
├── hooks/                 # 커스텀 훅
│   ├── useWebSocket.ts   # WebSocket 연결 관리
│   ├── useMarketData.ts  # 시세 데이터 폴링
│   └── useAuth.ts        # 인증 상태 관리
└── lib/
    ├── api.ts            # API 클라이언트
    └── utils.ts          # 유틸리티 함수
```

### 백엔드 컴포넌트 구조

```
app/
├── routers/              # API 엔드포인트
│   ├── auth.py          # 인증 (로그인, 회원가입, 토큰 갱신)
│   ├── market.py        # 시세 데이터 (시세, 차트, 인덱스)
│   ├── news.py          # 뉴스 피드
│   ├── portfolio.py     # 포트폴리오 관리
│   ├── orders.py        # 주문 실행
│   ├── options.py       # 옵션 데이터
│   ├── watchlist.py     # 관심 종목
│   ├── ai.py            # AI 분석
│   ├── settings.py      # 사용자 설정
│   └── websocket.py     # 실시간 시세 스트리밍
├── services/             # 비즈니스 로직
│   ├── market_service.py
│   ├── broker_service.py
│   ├── ai_service.py
│   └── cache_service.py
├── models/               # 데이터 모델
└── config.py             # 환경 설정
```

---

## 데이터 흐름

### 시세 데이터 흐름

```
외부 API (Alpha Vantage, Finnhub, Yahoo)
    │
    ▼ (요청)
Backend Market Service
    │
    ├─── Redis에 캐시 (TTL: 15초~5분)
    │
    ▼ (REST 응답 또는 WebSocket Push)
Frontend
    │
    ▼ (React State 업데이트)
UI 렌더링
```

### 주문 실행 흐름

```
사용자 주문 입력
    │
    ▼ POST /api/orders
Backend Order Router
    │
    ├─── 잔고/한도 확인
    ├─── 브로커 API 호출 (Alpaca/IB/한투)
    │
    ▼ (결과)
주문 상태 DB 저장
    │
    ▼ WebSocket 알림
Frontend 주문 상태 업데이트
```

### 인증 흐름

```
로그인 요청
    │
    ▼ POST /api/auth/login
비밀번호 검증 (bcrypt)
    │
    ├─── Access Token 발급 (30분)
    ├─── Refresh Token 발급 (7일)
    │
    ▼
클라이언트 메모리에 저장
    │
    ▼ (만료시)
Refresh Token으로 갱신
    │
    ▼ POST /api/auth/refresh
새 Access Token 발급
```

---

## API 설계

### 엔드포인트 목록

| 메서드 | 경로 | 설명 | 인증 |
|--------|------|------|------|
| POST | `/api/auth/login` | 로그인 | X |
| POST | `/api/auth/register` | 회원가입 | X |
| POST | `/api/auth/refresh` | 토큰 갱신 | X |
| GET | `/api/auth/me` | 내 정보 | O |
| GET | `/api/market/quote/{symbol}` | 종목 시세 | O |
| GET | `/api/market/chart/{symbol}` | 차트 데이터 | O |
| GET | `/api/market/indices` | 주요 지수 | O |
| GET | `/api/market/search` | 종목 검색 | O |
| GET | `/api/news` | 뉴스 목록 | O |
| GET | `/api/news/{id}` | 뉴스 상세 | O |
| GET | `/api/portfolio` | 포트폴리오 | O |
| GET | `/api/portfolio/holdings` | 보유 종목 | O |
| GET | `/api/portfolio/performance` | 수익률 | O |
| GET | `/api/watchlist` | 관심 종목 | O |
| POST | `/api/watchlist` | 종목 추가 | O |
| DELETE | `/api/watchlist/{symbol}` | 종목 삭제 | O |
| GET | `/api/orders` | 주문 이력 | O |
| POST | `/api/orders` | 주문 실행 | O |
| DELETE | `/api/orders/{id}` | 주문 취소 | O |
| GET | `/api/options/chain/{symbol}` | 옵션 체인 | O |
| GET | `/api/options/expirations/{symbol}` | 만기일 목록 | O |
| POST | `/api/ai/chat` | AI 대화 | O |
| GET | `/api/ai/analyze/{symbol}` | AI 분석 | O |
| GET | `/api/settings` | 설정 조회 | O |
| PUT | `/api/settings` | 설정 변경 | O |
| GET | `/api/settings/layout` | 레이아웃 조회 | O |
| PUT | `/api/settings/layout` | 레이아웃 저장 | O |
| WS | `/ws` | 실시간 데이터 | O |

### 응답 형식

모든 API 응답은 일관된 JSON 구조를 따릅니다:

```json
// 성공
{
  "data": { ... },
  "timestamp": "2024-01-01T00:00:00Z"
}

// 에러
{
  "detail": "에러 메시지",
  "status_code": 400
}
```

---

## WebSocket 프로토콜

### 연결 수립

```javascript
const ws = new WebSocket('wss://domain.com/ws?token=<access_token>');
```

### 메시지 형식

```json
// 구독 요청
{
  "type": "subscribe",
  "channel": "quote",
  "symbols": ["AAPL", "GOOGL", "005930.KS"]
}

// 시세 업데이트 (서버 -> 클라이언트)
{
  "type": "quote",
  "symbol": "AAPL",
  "data": {
    "price": 178.50,
    "change": 2.30,
    "change_percent": 1.31,
    "volume": 52341000,
    "timestamp": "2024-01-01T15:30:00Z"
  }
}

// 구독 해제
{
  "type": "unsubscribe",
  "channel": "quote",
  "symbols": ["AAPL"]
}

// 핑/퐁 (연결 유지)
{
  "type": "ping"
}
```

### 채널 종류

| 채널 | 설명 | 업데이트 주기 |
|------|------|--------------|
| `quote` | 실시간 시세 | 1-5초 |
| `orderbook` | 호가 데이터 | 1초 |
| `trade` | 체결 내역 | 실시간 |
| `order_status` | 주문 상태 변경 | 이벤트 |
| `alert` | 알림 (가격 도달 등) | 이벤트 |

---

## 상태 관리

### 프론트엔드 상태 구조

```
AppState
├── AuthState          # 인증 상태 (token, user)
├── MarketState        # 시세 데이터 (quotes, charts)
├── PortfolioState     # 포트폴리오 (holdings, performance)
├── WatchlistState     # 관심 종목
├── OrderState         # 주문 상태
├── LayoutState        # UI 레이아웃 (패널 위치/크기)
└── SettingsState      # 사용자 설정 (테마, 알림)
```

### 상태 관리 전략

- **React Context**: 인증, 설정 등 전역 상태
- **Component State**: UI 상호작용 (모달, 폼)
- **Server State**: React 쿼리 패턴 (시세, 뉴스 등 서버 데이터)
- **WebSocket State**: 실시간 데이터 (별도 훅으로 관리)

---

## 캐싱 전략

### Redis 캐시 계층

| 데이터 유형 | TTL | 갱신 전략 |
|------------|-----|-----------|
| 주식 시세 | 15초 | Cache-Aside |
| 차트 데이터 (1분봉) | 1분 | Cache-Aside |
| 차트 데이터 (일봉) | 5분 | Cache-Aside |
| 뉴스 목록 | 3분 | Cache-Aside |
| 기업 정보 | 1시간 | Cache-Aside |
| 옵션 체인 | 30초 | Cache-Aside |
| Rate Limit 카운터 | 가변 | TTL 기반 |
| 세션 데이터 | 24시간 | Write-Through |

### 캐시 키 네이밍

```
market:quote:{symbol}          # 시세
market:chart:{symbol}:{period} # 차트
news:list:{page}               # 뉴스 목록
user:session:{user_id}         # 세션
ratelimit:{ip}:{endpoint}      # Rate Limit
```

### 캐시 무효화

- TTL 기반 자동 만료 (주요 전략)
- 사용자 설정 변경시 즉시 무효화
- 주문 실행시 포트폴리오 캐시 무효화

---

## 데이터베이스 설계

### 주요 테이블

```
users
├── id (UUID, PK)
├── email (UNIQUE)
├── name
├── password_hash
├── created_at
└── updated_at

user_settings
├── id (UUID, PK)
├── user_id (FK -> users)
├── layout_config (JSONB)
├── theme
├── notifications_enabled
└── updated_at

watchlist_items
├── id (UUID, PK)
├── user_id (FK -> users)
├── symbol
├── added_at
└── notes

orders
├── id (UUID, PK)
├── user_id (FK -> users)
├── symbol
├── side (buy/sell)
├── type (market/limit/stop)
├── quantity
├── price
├── status (pending/filled/cancelled)
├── broker (alpaca/ib/kis)
├── broker_order_id
├── created_at
└── updated_at

broker_credentials
├── id (UUID, PK)
├── user_id (FK -> users)
├── broker_name
├── encrypted_api_key
├── encrypted_secret_key
├── is_paper (boolean)
└── updated_at
```

### 인덱스 전략

- `users.email`: UNIQUE 인덱스
- `orders.user_id + created_at`: 복합 인덱스 (주문 이력 조회)
- `watchlist_items.user_id`: 인덱스 (관심 종목 조회)
- `orders.status`: 부분 인덱스 (미체결 주문 조회)
