# BugBloom Terminal

> Bloomberg 스타일의 금융 터미널 - 실시간 시세 조회, AI 분석, 포트폴리오 관리, 주문 실행을 하나의 인터페이스에서

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)

---

## 프로젝트 개요

BugBloom Terminal은 전문 트레이더와 개인 투자자를 위한 오픈소스 금융 터미널입니다. Bloomberg Terminal의 핵심 기능을 웹 기반으로 구현하여, 별도의 고가 소프트웨어 없이도 전문적인 투자 환경을 제공합니다.

### 주요 기능

| 기능 | 설명 |
|------|------|
| 실시간 시세 | 미국/한국 주식 실시간 호가 및 차트 |
| AI 분석 | Gemini AI 기반 종목 분석 및 뉴스 요약 |
| 포트폴리오 | 보유 종목 관리, 수익률 추적, 자산 배분 |
| 주문 실행 | Alpaca, IB, 한국투자증권 브로커 연동 |
| 옵션 체인 | 옵션 가격표 조회 및 분석 |
| 뉴스 피드 | 실시간 금융 뉴스 및 공시 정보 |
| 워치리스트 | 관심 종목 모니터링 |
| 커스텀 레이아웃 | 드래그 앤 드롭으로 패널 배치 |

---

## 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                        클라이언트                              │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              Next.js 14 (App Router)                     │ │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐        │ │
│  │  │ 시세  │ │ 차트  │ │ 뉴스  │ │주문장│ │ AI  │         │ │
│  │  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘        │ │
│  └─────┼────────┼────────┼────────┼────────┼─────────────┘ │
└────────┼────────┼────────┼────────┼────────┼───────────────┘
         │  REST  │  REST  │  REST  │  REST  │  REST/WS
         ▼        ▼        ▼        ▼        ▼
┌─────────────────────────────────────────────────────────────┐
│                    Nginx (리버스 프록시)                       │
│              SSL 종료 / Rate Limiting / 캐싱                  │
└─────────────────────────┬───────────────────────────────────┘
                          │
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
┌─────────────┐  ┌──────────────┐  ┌─────────────┐
│   FastAPI   │  │  WebSocket   │  │   Static    │
│  REST API   │  │   Server     │  │   Files     │
│  (Port 8000)│  │  (실시간 시세) │  │             │
└──────┬──────┘  └──────┬───────┘  └─────────────┘
       │                │
       ▼                ▼
┌─────────────────────────────────────────────────────────────┐
│                      서비스 레이어                             │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐            │
│  │Market│ │ Auth │ │Order │ │  AI  │ │Cache │             │
│  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘            │
└─────┼────────┼────────┼────────┼────────┼─────────────────┘
      │        │        │        │        │
      ▼        ▼        ▼        ▼        ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│PostgreSQL│ │  Redis   │ │ 외부 API  │ │ 브로커   │
│  (인증,   │ │ (캐시,   │ │(시세 데이터)│ │(주문 실행)│
│  설정)    │ │  세션)   │ │          │ │          │
└──────────┘ └──────────┘ └──────────┘ └──────────┘
```

---

## 기술 스택

### 프론트엔드
- **프레임워크**: Next.js 14 (App Router)
- **언어**: TypeScript
- **스타일링**: Tailwind CSS
- **상태 관리**: React Context + Custom Hooks
- **차트**: Lightweight Charts (TradingView)
- **레이아웃**: react-grid-layout (드래그 앤 드롭)

### 백엔드
- **프레임워크**: FastAPI (Python 3.11+)
- **데이터베이스**: PostgreSQL 15
- **캐시**: Redis 7
- **인증**: JWT (Access + Refresh Token)
- **WebSocket**: 실시간 시세 스트리밍
- **AI**: Google Gemini API

### 인프라
- **컨테이너**: Docker + Docker Compose
- **리버스 프록시**: Nginx
- **SSL**: Let's Encrypt (Certbot)

---

## 빠른 시작 (Quick Start)

### 사전 요구사항

- Docker Desktop (v24+)
- Docker Compose (v2+)
- Git

### 1단계: 저장소 클론

```bash
git clone https://github.com/your-org/bugbloom.git
cd bugbloom
```

### 2단계: 환경 변수 설정

```bash
cp .env.example .env
```

`.env` 파일을 열고 최소한 다음 값을 설정하세요:

```env
# 필수 - 보안
JWT_SECRET_KEY=<강력한_랜덤_문자열>

# 권장 - 시세 데이터
ALPHA_VANTAGE_KEY=<무료_키_발급>
FINNHUB_API_KEY=<무료_키_발급>

# 선택 - AI 기능
GEMINI_API_KEY=<Google_AI_Studio에서_발급>
```

> API 키 발급 방법: [docs/API_KEYS.md](docs/API_KEYS.md) 참조

### 3단계: Docker로 실행

```bash
# 개발 환경 (nginx 제외)
docker-compose up -d

# 운영 환경 (nginx + SSL 포함)
docker-compose --profile production up -d
```

### 4단계: 접속

- **프론트엔드**: http://localhost:3000
- **백엔드 API**: http://localhost:8000
- **API 문서 (Swagger)**: http://localhost:8000/docs

---

## 로컬 개발 (Docker 없이)

### 백엔드 실행

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 프론트엔드 실행

```bash
cd frontend
npm install
npm run dev
```

---

## 프로젝트 구조

```
bugbloom/
├── frontend/               # Next.js 14 프론트엔드
│   ├── src/
│   │   ├── app/           # App Router 페이지
│   │   ├── components/    # UI 컴포넌트
│   │   ├── hooks/         # 커스텀 React Hooks
│   │   ├── lib/           # API 클라이언트, 유틸리티
│   │   └── types/         # TypeScript 타입 정의
│   ├── public/            # 정적 파일
│   └── package.json
├── backend/                # FastAPI 백엔드
│   ├── app/
│   │   ├── routers/       # API 라우터 (엔드포인트)
│   │   ├── models/        # 데이터베이스 모델
│   │   ├── services/      # 비즈니스 로직
│   │   └── config.py      # 설정 관리
│   ├── main.py            # 애플리케이션 진입점
│   └── requirements.txt
├── docs/                   # 프로젝트 문서
│   ├── API_KEYS.md        # API 키 발급 가이드
│   ├── ARCHITECTURE.md    # 시스템 아키텍처
│   ├── BROKER_INTEGRATION.md  # 브로커 연동 가이드
│   ├── DATA_POLICY.md    # 데이터 정책
│   ├── DEPLOYMENT.md     # 배포 가이드
│   ├── GEMINI_SETUP.md   # AI 설정 가이드
│   ├── LAYOUT_CUSTOMIZATION.md  # 레이아웃 커스터마이징
│   └── SECURITY.md       # 보안 문서
├── docker-compose.yml      # Docker 서비스 구성
├── nginx.conf              # Nginx 설정
├── .env.example            # 환경 변수 템플릿
└── README.md               # 이 문서
```

---

## 문서 목록

| 문서 | 설명 |
|------|------|
| [API 키 발급 가이드](docs/API_KEYS.md) | 각 서비스 API 키 발급 방법 및 무료 한도 |
| [시스템 아키텍처](docs/ARCHITECTURE.md) | 전체 시스템 구조, 데이터 흐름, API 설계 |
| [브로커 연동](docs/BROKER_INTEGRATION.md) | Alpaca, IB, 한국투자증권 설정 방법 |
| [데이터 정책](docs/DATA_POLICY.md) | 데이터 소싱 정책, 실시간/지연 구분 |
| [배포 가이드](docs/DEPLOYMENT.md) | 로컬/Docker/클라우드 배포 방법 |
| [AI 설정](docs/GEMINI_SETUP.md) | Gemini AI API 설정 및 기능 설명 |
| [레이아웃 커스터마이징](docs/LAYOUT_CUSTOMIZATION.md) | 터미널 레이아웃 사용자 정의 |
| [보안](docs/SECURITY.md) | 보안 구현 상세 및 모범 사례 |

---

## 환경 변수 요약

전체 목록 및 상세 설명은 [.env.example](.env.example)을 참조하세요.

| 변수 | 필수 | 설명 |
|------|------|------|
| `JWT_SECRET_KEY` | O | JWT 토큰 서명 비밀 키 |
| `DATABASE_URL` | O | 데이터베이스 연결 문자열 |
| `REDIS_URL` | O | Redis 연결 URL |
| `ALPHA_VANTAGE_KEY` | - | Alpha Vantage 시세 API |
| `FINNHUB_API_KEY` | - | Finnhub 시세 API |
| `GEMINI_API_KEY` | - | Google Gemini AI |
| `ALPACA_API_KEY` | - | Alpaca 브로커 (거래시 필수) |
| `KOREA_INVEST_APP_KEY` | - | 한국투자증권 (한국 주식 거래시 필수) |

---

## 기여 방법

1. 이 저장소를 Fork합니다
2. Feature 브랜치를 생성합니다 (`git checkout -b feature/amazing-feature`)
3. 변경사항을 커밋합니다 (`git commit -m 'feat: 새로운 기능 추가'`)
4. 브랜치에 Push합니다 (`git push origin feature/amazing-feature`)
5. Pull Request를 생성합니다

### 커밋 메시지 규칙

```
feat: 새로운 기능 추가
fix: 버그 수정
docs: 문서 수정
style: 코드 포맷팅 (기능 변경 없음)
refactor: 리팩토링
test: 테스트 추가/수정
chore: 빌드, 설정 등 기타 변경
```

---

## 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

---

## 면책 조항

BugBloom Terminal은 교육 및 개인 투자 도구 목적으로 제작되었습니다. 이 소프트웨어를 사용한 투자 결과에 대해 개발자는 책임을 지지 않습니다. 실제 거래 전 반드시 리스크를 이해하고 자신의 판단 하에 투자하세요.
