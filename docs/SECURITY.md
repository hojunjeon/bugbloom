# 보안 문서

BugBloom Terminal의 보안 구현 상세 및 운영 시 보안 지침을 설명합니다.

---

## 목차

1. [API 키 보안](#api-키-보안)
2. [JWT 인증](#jwt-인증)
3. [비밀번호 처리](#비밀번호-처리)
4. [CORS 설정](#cors-설정)
5. [Rate Limiting](#rate-limiting)
6. [HTTPS 요구사항](#https-요구사항)
7. [세션 관리](#세션-관리)
8. [데이터 암호화](#데이터-암호화)
9. [보안 헤더](#보안-헤더)
10. [보안 체크리스트](#보안-체크리스트)

---

## API 키 보안

### 저장 원칙

- API 키는 **서버 측 환경 변수**로만 저장합니다
- 프론트엔드(브라우저)에 API 키를 절대 노출하지 않습니다
- `localStorage`, `sessionStorage`, 쿠키에 API 키를 저장하지 않습니다
- 사용자의 브로커 API 키는 데이터베이스에 **AES-256 암호화**하여 저장합니다

### 키 암호화 흐름

```
사용자 입력 (브로커 키)
    │
    ▼ HTTPS 전송
서버에서 수신
    │
    ▼ AES-256-GCM 암호화
데이터베이스에 저장 (암호문)
    │
    ▼ 사용시 복호화
브로커 API 호출
```

### 환경 변수 관리

```bash
# 절대 하지 마세요
git add .env              # .env 파일 커밋 금지
echo $API_KEY > file.txt  # 키를 파일에 저장 금지

# 올바른 방법
cp .env.example .env      # 템플릿에서 복사
chmod 600 .env            # 소유자만 읽기/쓰기
```

---

## JWT 인증

### 토큰 구조

| 토큰 유형 | 만료 시간 | 용도 |
|-----------|-----------|------|
| Access Token | 30분 | API 요청 인증 |
| Refresh Token | 7일 | Access Token 갱신 |

### 토큰 흐름

```
1. 로그인 요청 (email + password)
      │
      ▼
2. 서버: 비밀번호 검증 (bcrypt)
      │
      ▼
3. Access Token + Refresh Token 발급
      │
      ▼
4. 클라이언트: Access Token을 메모리에 저장
   (localStorage 사용 금지 - XSS 방어)
      │
      ▼
5. API 요청시 Authorization: Bearer <token> 헤더 포함
      │
      ▼
6. Access Token 만료시 Refresh Token으로 갱신
```

### 보안 구현

- **서명 알고리즘**: HS256 (대칭 키)
- **비밀 키 길이**: 최소 64자 권장
- **토큰 저장**: 프론트엔드에서 JavaScript 변수(메모리)에만 저장
- **Refresh Token**: httpOnly 쿠키로 전달 (XSS 방어)
- **토큰 무효화**: 로그아웃시 서버측 블랙리스트에 등록

### 비밀 키 생성 방법

```bash
# Python으로 안전한 키 생성
python -c "import secrets; print(secrets.token_urlsafe(64))"

# OpenSSL으로 생성
openssl rand -base64 64
```

---

## 비밀번호 처리

### 해싱 알고리즘

- **bcrypt** 사용 (cost factor: 12)
- 평문 비밀번호는 절대 저장/로깅하지 않습니다
- 비밀번호 비교는 timing-safe 함수 사용

### 비밀번호 정책

| 규칙 | 최소 요구사항 |
|------|--------------|
| 길이 | 8자 이상 |
| 복잡성 | 영문 + 숫자 조합 |
| 재사용 | 이전 5개 비밀번호 재사용 금지 |
| 시도 제한 | 5회 실패시 15분 잠금 |

---

## CORS 설정

### 개발 환경

```python
CORS_ORIGINS = ["http://localhost:3000", "http://localhost:8000"]
```

### 운영 환경

```python
# .env 파일에서 설정
CORS_ORIGINS=https://your-domain.com
```

### 보안 규칙

- `*` (와일드카드) 사용 금지 (운영 환경)
- 신뢰할 수 있는 도메인만 허용
- credentials 포함 요청은 명시적 오리진 필수
- 사전 요청(Preflight) 결과 캐시: 600초

---

## Rate Limiting

### 적용 규칙

| 엔드포인트 | 제한 | 기간 |
|-----------|------|------|
| `/api/auth/login` | 5회 | 1분 |
| `/api/auth/register` | 3회 | 1시간 |
| `/api/*` (일반) | 30회 | 1초 |
| `/api/ai/*` | 10회 | 1분 |
| WebSocket | 동시 접속 5개 | - |

### 구현 방식

- **Redis 기반** Sliding Window 알고리즘
- IP 주소 + 사용자 ID 조합으로 추적
- Rate Limit 초과시 HTTP 429 응답
- `X-RateLimit-Remaining` 헤더로 잔여 횟수 반환

### Nginx 레벨 Rate Limiting

```nginx
# nginx.conf에서 설정
limit_req_zone $binary_remote_addr zone=api:10m rate=30r/s;
limit_req_zone $binary_remote_addr zone=auth:10m rate=5r/m;
```

---

## HTTPS 요구사항

### 운영 환경 필수

- 모든 통신은 **TLS 1.2 이상** 사용
- HTTP 요청은 자동으로 HTTPS로 리다이렉트
- HSTS (HTTP Strict Transport Security) 헤더 적용
- SSL/TLS 인증서: Let's Encrypt (무료, 자동 갱신)

### WebSocket 보안

- 운영 환경에서는 반드시 `wss://` (WebSocket Secure) 사용
- 개발 환경에서만 `ws://` 허용

### 인증서 관리

```bash
# 자동 갱신 확인
docker-compose run --rm certbot renew --dry-run

# 인증서 상태 확인
docker-compose run --rm certbot certificates
```

---

## 세션 관리

### 세션 보안 정책

- 30분 비활동시 자동 로그아웃
- 동시 세션 수 제한: 최대 5개 디바이스
- 새로운 디바이스 로그인시 알림
- 로그아웃시 모든 토큰 무효화 옵션

### 세션 저장소

- **Redis**를 세션 저장소로 사용
- TTL (Time To Live) 자동 만료
- 서버 재시작시에도 세션 유지

---

## 데이터 암호화

### 전송 중 암호화 (In Transit)

- TLS 1.2+ (HTTPS)
- WebSocket: WSS (TLS)

### 저장 시 암호화 (At Rest)

- 사용자 비밀번호: bcrypt 해시
- 브로커 API 키: AES-256-GCM 암호화
- 데이터베이스: 볼륨 암호화 권장 (LUKS/BitLocker)

### 민감 데이터 분류

| 데이터 유형 | 저장 방식 | 접근 제어 |
|------------|-----------|-----------|
| 비밀번호 | bcrypt 해시 | 비교만 가능 |
| 브로커 API 키 | AES-256 암호화 | 본인만 복호화 |
| JWT Secret | 환경 변수 | 서버만 접근 |
| 개인정보 | PostgreSQL | 인증 필수 |
| 시장 데이터 | Redis 캐시 | 공개 |

---

## 보안 헤더

Nginx에서 모든 응답에 다음 보안 헤더를 추가합니다:

```nginx
# XSS 방어
X-XSS-Protection: 1; mode=block

# MIME 타입 스니핑 방지
X-Content-Type-Options: nosniff

# Clickjacking 방어
X-Frame-Options: SAMEORIGIN

# Referrer 정보 제한
Referrer-Policy: strict-origin-when-cross-origin

# HSTS (2년)
Strict-Transport-Security: max-age=63072000; includeSubDomains; preload

# CSP (Content Security Policy)
Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; ...
```

---

## 보안 체크리스트

### 배포 전 확인사항

- [ ] `JWT_SECRET_KEY`가 강력한 랜덤 문자열로 변경되었는가?
- [ ] `DEBUG=false`로 설정되었는가?
- [ ] `.env` 파일이 `.gitignore`에 포함되었는가?
- [ ] HTTPS가 활성화되었는가?
- [ ] CORS_ORIGINS에 운영 도메인만 설정되었는가?
- [ ] 데이터베이스 비밀번호가 변경되었는가?
- [ ] Rate Limiting이 활성화되었는가?
- [ ] 불필요한 포트가 방화벽에 의해 차단되었는가?
- [ ] 로그에 민감 정보가 출력되지 않는가?
- [ ] 정기 보안 업데이트 계획이 있는가?

### 정기 보안 점검

- **주간**: 비정상 로그인 시도 확인
- **월간**: 의존성 보안 취약점 스캔 (`npm audit`, `pip-audit`)
- **분기별**: SSL 인증서 만료일 확인, 보안 패치 적용
- **연간**: 전체 보안 감사, 비밀번호 정책 검토
