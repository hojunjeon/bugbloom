# 배포 가이드

BugBloom Terminal의 배포 방법을 단계별로 안내합니다.

---

## 목차

1. [로컬 개발 환경](#로컬-개발-환경)
2. [Docker 배포](#docker-배포)
3. [운영 환경 배포](#운영-환경-배포)
4. [HTTPS 설정 (Let's Encrypt)](#https-설정-lets-encrypt)
5. [클라우드 배포](#클라우드-배포)
6. [모니터링 및 로깅](#모니터링-및-로깅)

---

## 로컬 개발 환경

### 사전 요구사항

- Python 3.11+
- Node.js 18+
- Redis (선택 - 없으면 캐시 비활성화)
- PostgreSQL (선택 - SQLite로 대체 가능)

### 백엔드 설정

```bash
cd backend

# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp ../.env.example ../.env
# .env 파일 편집하여 필요한 값 입력

# 데이터베이스 마이그레이션
python -m alembic upgrade head

# 개발 서버 실행
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 프론트엔드 설정

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

### 접속 확인

- 프론트엔드: http://localhost:3000
- 백엔드 API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

---

## Docker 배포

### 사전 요구사항

- Docker Desktop v24+
- Docker Compose v2+

### 개발 환경 실행

```bash
# .env 파일 준비
cp .env.example .env
# .env 파일 편집

# 서비스 시작 (postgres, redis, backend, frontend)
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 특정 서비스 로그
docker-compose logs -f backend

# 서비스 중지
docker-compose down

# 볼륨 포함 완전 삭제 (데이터 삭제됨!)
docker-compose down -v
```

### 서비스 상태 확인

```bash
docker-compose ps
docker-compose exec backend python -c "print('Backend OK')"
docker-compose exec postgres pg_isready
docker-compose exec redis redis-cli ping
```

---

## 운영 환경 배포

### Nginx + SSL 포함 실행

```bash
# 운영 프로필로 시작 (nginx + certbot 포함)
docker-compose --profile production up -d
```

### 환경 변수 (운영 환경 필수 변경)

```env
# .env (운영 환경)
DEBUG=false
ENV=production

# 강력한 비밀 키 생성
JWT_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(64))")

# PostgreSQL (Docker 내부 통신)
DATABASE_URL=postgresql+asyncpg://bugbloom:secure_password@postgres:5432/bugbloom
POSTGRES_PASSWORD=secure_password

# CORS (실제 도메인으로 변경)
CORS_ORIGINS=https://your-domain.com

# 프론트엔드 URL (실제 도메인)
NEXT_PUBLIC_API_URL=https://your-domain.com
NEXT_PUBLIC_WS_URL=wss://your-domain.com
```

---

## HTTPS 설정 (Let's Encrypt)

### 최초 인증서 발급

```bash
# 1. nginx.conf에서 도메인 설정 변경
# ssl_certificate, ssl_certificate_key 경로의 'your-domain.com' 수정

# 2. 우선 HTTP만으로 nginx 시작 (인증서 없이)
# nginx.conf에서 SSL 서버 블록을 임시 주석 처리

# 3. Certbot으로 인증서 발급
docker-compose run --rm certbot certonly \
  --webroot \
  --webroot-path=/var/www/certbot \
  -d your-domain.com \
  -d www.your-domain.com \
  --email admin@your-domain.com \
  --agree-tos \
  --no-eff-email

# 4. SSL 서버 블록 주석 해제 후 nginx 재시작
docker-compose restart nginx
```

### 인증서 자동 갱신

`docker-compose.yml`의 certbot 서비스가 12시간마다 자동 갱신을 시도합니다. 별도 설정 불필요합니다.

### 수동 갱신

```bash
docker-compose run --rm certbot renew
docker-compose restart nginx
```

---

## 클라우드 배포

### AWS (EC2 + Docker)

#### 1. EC2 인스턴스 생성

- **인스턴스 유형**: t3.medium (최소 사양)
- **OS**: Ubuntu 22.04 LTS
- **스토리지**: 30GB SSD
- **보안 그룹**: 80, 443, 22 포트 개방

#### 2. 서버 설정

```bash
# Docker 설치
sudo apt update
sudo apt install docker.io docker-compose-v2 -y
sudo usermod -aG docker $USER

# 저장소 클론
git clone https://github.com/your-org/bugbloom.git
cd bugbloom

# 환경 변수 설정
cp .env.example .env
nano .env  # 운영 환경 값으로 수정

# 서비스 시작
docker compose --profile production up -d
```

#### 3. 도메인 연결

- Route 53 또는 외부 DNS에서 A 레코드를 EC2 Elastic IP로 지정
- nginx.conf에 도메인 적용
- Let's Encrypt 인증서 발급

### GCP (Cloud Run)

#### 1. 백엔드 배포

```bash
# Container Registry에 이미지 Push
gcloud builds submit --tag gcr.io/PROJECT_ID/bugbloom-backend ./backend

# Cloud Run 서비스 생성
gcloud run deploy bugbloom-backend \
  --image gcr.io/PROJECT_ID/bugbloom-backend \
  --platform managed \
  --region asia-northeast3 \
  --allow-unauthenticated \
  --set-env-vars="DATABASE_URL=..."
```

#### 2. 프론트엔드 배포

```bash
# Vercel 또는 Cloud Run으로 배포
gcloud builds submit --tag gcr.io/PROJECT_ID/bugbloom-frontend ./frontend

gcloud run deploy bugbloom-frontend \
  --image gcr.io/PROJECT_ID/bugbloom-frontend \
  --platform managed \
  --region asia-northeast3 \
  --allow-unauthenticated
```

#### 3. 데이터베이스

- Cloud SQL (PostgreSQL) 인스턴스 생성
- Memorystore (Redis) 인스턴스 생성
- VPC Connector로 Cloud Run과 연결

---

## 모니터링 및 로깅

### Docker 로그 관리

```bash
# 실시간 로그 확인
docker-compose logs -f --tail=100

# 특정 서비스
docker-compose logs -f backend

# 로그 파일 크기 제한 (docker-compose.yml에 추가)
# logging:
#   driver: "json-file"
#   options:
#     max-size: "10m"
#     max-file: "3"
```

### 상태 확인 엔드포인트

```bash
# 백엔드 헬스 체크
curl http://localhost:8000/api/health

# 응답 예시
# {"status": "healthy", "database": "connected", "redis": "connected"}
```

### 권장 모니터링 도구

- **로그 수집**: Loki + Grafana 또는 CloudWatch
- **메트릭**: Prometheus + Grafana
- **에러 추적**: Sentry
- **APM**: Datadog 또는 New Relic

---

## 문제 해결

### 일반적인 문제

| 증상 | 원인 | 해결 방법 |
|------|------|-----------|
| 백엔드 시작 안됨 | PostgreSQL 연결 실패 | `docker-compose logs postgres`로 확인 |
| 프론트엔드 빈 화면 | API URL 설정 오류 | `NEXT_PUBLIC_API_URL` 확인 |
| WebSocket 연결 실패 | nginx 프록시 설정 | nginx.conf의 WebSocket 블록 확인 |
| CORS 에러 | CORS_ORIGINS 미설정 | `.env`에서 프론트엔드 URL 추가 |
| SSL 인증서 오류 | 인증서 미발급/만료 | Certbot 갱신 실행 |

### 로그 위치

- Backend: `docker-compose logs backend`
- Frontend: `docker-compose logs frontend`
- Nginx: `docker-compose logs nginx`
- PostgreSQL: `docker-compose logs postgres`
