# CAMA / FoundationStem 마이그레이션 작업 현황

> **작성 목적:** Cursor 세션 재시작 시 컨텍스트 복구용  
> **최종 갱신:** 2026-05-30  
> **진행 순서:** Phase 1 (FoundationStem) → Phase 2 (Billive)

관련 문서: [MIGRATION_ROADMAP.md](./MIGRATION_ROADMAP.md) (요약 로드맵)

---

## 1. 의사결정 요약

| 주제 | 결정 |
|------|------|
| FSM 백엔드 | **Supabase Cloud** 유지 (Gabia에 DB 올리지 않음) |
| Billive API | **Gabia 컨테이너 호스팅** (JDK 17, Spring Boot 2.5.x) |
| Billive DB | AWS RDS 접근 불가 → **greenfield** (MyBatis XML로 DDL 역공학) |
| 도메인 | **`cama.ai.kr`** 구매 예정 |
| 서브도메인 | `api.cama.ai.kr` (API), `admin.cama.ai.kr` (관리자) — **도메인 1개 + 서브도메인** |
| Gabia 호스팅 사양 | API: **메모리 2GB** 권장, 디스크 **웹 5GB** 권장 (이미지 로컬 저장 시) |
| AWS 데이터 | 덤프 없음 → 빈 DB + 시드/수동 입력 |
| Cursor DNS | **불가** — 가비아 My가비아에서 DNS 설정 |

---

## 2. 프로젝트 맵 (`F:\cama_pjt`)

| 폴더 | 역할 | 백엔드 | 상태 |
|------|------|--------|------|
| `foundationstem_fsm_client` | 환자 Flutter | Supabase | ✅ 마이그레이션 완료 |
| `foundationstem_fsm` | 의사 Flutter | Supabase | ✅ 마이그레이션 완료 |
| `foundationstem_fsm_client/supabase/` | FSM 공용 SQL | Supabase Postgres | ✅ 스키마 적용됨 |
| `cama-plus-server` | Billive Spring API | AWS RDS → **Gabia 예정** | 🔄 부분 완료 |
| `cama-doctor` | Billive React Admin | `api.billive.me` | ❌ 미착수 |
| `cama_loreal_v2/server` | Gabia Spring 참고 템플릿 | Gabia MySQL | 참고용 |
| `docs/` | 마이그레이션 문서 | — | 본 문서 |

**코드 간 직접 링크 없음:** FSM 스택 ↔ Billive 스택은 별도 제품.

---

## 3. Phase 1 — FoundationStem (완료)

### 3.1 환자 앱 `foundationstem_fsm_client`

- Firebase → **`supabase_flutter`**
- 핵심 경로:
  - `lib/core/supabase/` — `supabase_options.dart`, `supabase_tables.dart`, `supabase_client_provider.dart`
  - Auth, signup, home, ask, ask_detail, account → Supabase streams/inserts
- `flutter analyze lib` — 이슈 없음
- `lib/firebase_options.dart` — 삭제됨

### 3.2 의사 앱 `foundationstem_fsm`

- Firebase → **Supabase** (Storage 포함 care-track 이미지)
- `lib/core/supabase/` — 환자 앱과 동일 Supabase 프로젝트
- Android: `google-services` Gradle 제거
- **버그 수정:** 기존 의사 앱은 `ask.doctor_id == auth.uid` 필터였으나, 환자 앱은 마스터 `doctor_id`(예: `doc-001`) 저장 → **`doctor_user` 테이블로 연결 후 RLS 수정**

### 3.3 Supabase 프로젝트

- URL: `https://yyhlaxknbyaarxkxwywg.supabase.co`
- 키 위치: `foundationstem_fsm_client/lib/core/supabase/supabase_options.dart`  
  (또는 `--dart-define=SUPABASE_URL`, `SUPABASE_ANON_KEY`)
- MCP: `user-supabase` — `apply_migration`, `execute_sql` 사용 가능

### 3.4 DB 스키마 (적용 완료)

| 테이블 | 용도 |
|--------|------|
| `hospital`, `doctor` | 마스터 병원/의사 |
| `client` | 환자 프로필 |
| `doctor_user` | **Auth UID ↔ 마스터 doctor_id** (의사 앱) |
| `ask`, `ask_answer` | 문의/답변 |
| `care_track` | 건강 콘텐츠 (`author_id` 컬럼 추가) |

SQL 파일:

```
foundationstem_fsm_client/supabase/
├── schema.sql
├── seed.sql
├── RUN_IN_DASHBOARD.sql
└── migrations/
    ├── 20260530000000_foundationstem_schema.sql
    └── 20260530100000_doctor_user_and_care_track_author.sql
```

Storage: bucket `care-track` (공개), RLS 정책 포함.

### 3.5 Phase 1 미완 / 선택

- [ ] FSM 의사 관리 웹 MVP
- [ ] `cama.ai.kr` 랜딩 (일반 웹호스팅)
- [ ] Firebase `cama-v2` 데이터 이전 (AWS/Firebase 접근 시)

### 3.6 로컬 실행

```bash
cd F:\cama_pjt\foundationstem_fsm_client
flutter pub get && flutter run

cd F:\cama_pjt\foundationstem_fsm
flutter pub get && flutter run
```

---

## 4. Phase 2 — Billive (`cama-plus-server`) 진행 현황

### 4.1 JDK / Spring Boot 업그레이드 ✅

| 항목 | 이전 | 현재 |
|------|------|------|
| Java | 11 | **17** (major version 61 확인) |
| Spring Boot | 2.3.4 | **2.5.15** |
| Lombok | 1.18.20 | 1.18.34 |

```bash
cd F:\cama_pjt\cama-plus-server
# JDK 17+ 권장 (로컬은 jdk-19로 빌드함)
set JAVA_HOME=C:\Program Files\Java\jdk-19
mvn clean test
mvn clean package
```

산출물: `target/cama-back-1.0-SNAPSHOT.jar`

### 4.2 Gabia 프로필 ✅

| 프로필 | DB | 실행 |
|--------|-----|------|
| `gabia` | PostgreSQL (권장) | `--spring.profiles.active=gabia` |
| `gabia-mysql` | MySQL 8.0 | `--spring.profiles.active=gabia-mysql` |

파일:

- `src/main/resources/application-gabia.yml`
- `src/main/resources/application-gabia-mysql.yml`
- `scripts/gabia.env.example`

**필수 env:** `DB_URL`, `DB_USER`, `DB_PASSWORD`, `JWT_CLIENT_SECRET`, `IAMPORT_KEY`, `IAMPORT_SECRET`  
**이미지:** `FILE_STORAGE_PATH`, `IMAGE_CDN_BASE_URL` (기본 `https://api.cama.ai.kr/files`)

### 4.3 이미지 스토리지 ✅ (Gabia 로컬)

| `cama.hosting.storage-type` | 동작 |
|-----------------------------|------|
| `local` | Gabia 디스크 저장 + `/files/**` 로 공개 (gabia 프로필 기본) |
| `s3` | AWS S3 (legacy, `local`/`prd` 기본) |

코드:

- `service/storage/ImageStorageService.java`
- `LocalImageStorageService.java`, `S3ImageStorageService.java`
- `LocalImageResourceConfig.java` — 정적 파일 서빙
- `SecurityConfig` — `GET /files/**` permitAll

**주의:** DB에 남은 CloudFront URL(`d3n20da161n8ia.cloudfront.net`)은 **파일 마이그레이션 없으면 깨짐**.

### 4.4 테스트 설정 ✅

- `src/test/resources/application-test.yml` — H2 in-memory
- `src/test/resources/application.properties` — `spring.profiles.active=test`, `storage-type=local`
- `RunApplicationTests` — `@ActiveProfiles("test")`

### 4.5 DDL 역공학 (초안만) 🔄

```powershell
powershell -File F:\cama_pjt\cama-plus-server\scripts\extract_mybatis_schema.ps1
```

→ `cama-plus-server/docs/billive_schema_draft.sql` (43 tables, **컬럼 타입 미완**)

---

## 5. Gabia 배포 계획

### 5.1 권장 구성

```
cama.ai.kr
├── api.cama.ai.kr     → 컨테이너 호스팅 (Spring Boot JAR, port 8080)
├── admin.cama.ai.kr   → 일반 웹호스팅 (React build) 또는 API 서버 Nginx
└── (FSM Flutter)      → Supabase 직접 (이 도메인 불필요)

컨테이너: JDK 17, Spring Boot 2.5.x, PostgreSQL 11 또는 MySQL 8.0
```

### 5.2 호스팅 사양 (합의)

| 항목 | 권장 | 이유 |
|------|------|------|
| 메모리 | **2GB** | Spring Boot + 200MB 업로드 |
| 웹(디스크) | **5GB** | JAR + **로컬 이미지** + 로그 |
| 메모리 1GB / 웹 1GB | 비추천 | OOM·디스크 부족 위험 |

### 5.3 Gabia 실행 예시

```bash
export SPRING_PROFILES_ACTIVE=gabia
export DB_URL=jdbc:postgresql://HOST:5432/cama
export DB_USER=cama
export DB_PASSWORD=***
export JWT_CLIENT_SECRET=***
export IAMPORT_KEY=***
export IAMPORT_SECRET=***
export FILE_STORAGE_PATH=/home/cama/files    # 영구 볼륨 경로
export IMAGE_CDN_BASE_URL=https://api.cama.ai.kr/files

java -jar cama-back-1.0-SNAPSHOT.jar
```

---

## 6. 아직 처리되지 않은 항목 (재시작 후 우선순위)

### P0 — Gabia 실배포 전 필수

- [ ] Gabia DB 생성 + **DDL/시드** (`billive_schema_draft.sql` 보완 → Flyway 등)
- [ ] **`cama-doctor`** API URL: `api.billive.me` → `https://api.cama.ai.kr`
- [ ] **`cama-doctor`** 배포: AWS S3/CloudFront → Gabia 정적 호스팅
- [ ] `cama.ai.kr` DNS (My가비아): `api`, `admin` A/CNAME
- [ ] Gabia **영구 볼륨**에 `FILE_STORAGE_PATH` 마운트
- [ ] 운영 시 **`gabia` 프로필만** 사용 (`prd`/`local` 실수 방지)

### P1 — 레거시·보안 정리

- [ ] `application.yml` **평문 시크릿** (AWS 키, DB 비밀번호, JWT, IAMPORT) → env 이전
- [ ] 리포지토리 내 자격증명 **폐기·로테이션**:
  - `src/main/resources/firebase/*.json`
  - `src/main/resources/apple/*.p8`
  - `logback-spring.xml` Slack webhook
- [ ] AWS EB 잔재 제거 또는 분리:
  - `Procfile`, `.ebextensions/`, `pom.xml` antrun EB zip
- [ ] `local`/`prd` 프로필 AWS RDS URL deprecated 처리

### P2 — 기술 부채 (지원 종료 대응)

- [ ] Spring Boot **3.x** + Spring Security 6 (WebSecurityConfigurerAdapter 제거)
- [ ] Springfox 2.9.2 → **springdoc-openapi**
- [ ] `javax.xml.bind.DatatypeConverter` → `Base64.getDecoder()`
- [ ] `PostgreSQL9Dialect` → PostgreSQL10+ (local/prd yml)
- [ ] AWS SDK v1 → v2 (S3 legacy 제거 시 불필요)
- [ ] Billive **Firebase FCM** — 유지 vs 대체 결정
- [ ] PostgreSQL 11 (Gabia) — 가능하면 **12+** 선택

---

## 7. 레거시 vs 처리 여부 (체크리스트)

| 항목 | Gabia 경로 | legacy (AWS/Billive) | 비고 |
|------|:----------:|:--------------------:|------|
| Java 17 | ✅ | — | |
| Spring Boot 2.5.15 | ✅ | 2.3 제거 | 2.x OSS 지원 종료 |
| Supabase FSM | ✅ | Firebase 제거 | |
| Gabia DB 프로필 | ✅ | RDS URL in yml | prd/local 잔존 |
| Gabia 로컬 이미지 | ✅ | S3 optional | |
| EB 배포 zip | — | ❌ 잔존 | |
| api.billive.me (admin) | — | ❌ | |
| DB DDL in repo | — | ❌ | draft만 |
| 시크릿 env화 (Gabia) | ✅ | ❌ local/prd | |
| Boot 3 / Security 6 | — | ❌ | |

---

## 8. 주요 파일 빠른 참조

### FSM (Supabase)

```
foundationstem_fsm_client/
  lib/core/supabase/
  lib/main.dart
  supabase/migrations/

foundationstem_fsm/
  lib/core/supabase/
  lib/presentation/   # auth, ask, care_track 등 Supabase 전환 완료
```

### Billive API

```
cama-plus-server/
  pom.xml                          # Java 17, Boot 2.5.15
  src/main/resources/
    application.yml                # legacy local/prd (AWS RDS)
    application-gabia.yml          # Gabia Postgres + local storage
    application-gabia-mysql.yml
  src/main/java/.../service/storage/
  src/main/java/.../config/CamaHostingProperties.java
  scripts/gabia.env.example
  scripts/extract_mybatis_schema.ps1
  docs/billive_schema_draft.sql
  Procfile, .ebextensions/          # AWS EB (미정리)
```

### Billive Admin

```
cama-doctor/
  src/services/apis/mainApiClient.ts   # baseURL: api.billive.me (하드코딩)
  package.json                         # deploy:dev/prod → aws s3 sync
```

### 문서

```
docs/
  PROJECT_MIGRATION_STATUS.md   ← 본 문서
  MIGRATION_ROADMAP.md          ← 요약 로드맵
```

---

## 9. 알려진 이슈 / 블로커

1. **AWS RDS / S3 / Firebase `cama-v2` 데이터** — 접근 권한 없음 → greenfield
2. **Supabase CLI DB 직접 연결** — 에이전트 PC에서 IPv6/pooler 이슈 → **MCP `apply_migration`으로 스키마 적용 성공**
3. **Android Kotlin incremental cache** — C: pub-cache vs F: project 경로 충돌 (환경 이슈)
4. **Chat에 노출된 비밀번호** — 로테이션 권장, **커밋 금지**
5. **컨테이너 재배포 시** `FILE_STORAGE_PATH`가 비영구면 **이미지 소실**

---

## 10. 테스트·검증 명령 모음

```bash
# FSM 환자
cd F:\cama_pjt\foundationstem_fsm_client && flutter analyze lib

# FSM 의사
cd F:\cama_pjt\foundationstem_fsm && flutter analyze lib

# Billive API
cd F:\cama_pjt\cama-plus-server
set JAVA_HOME=C:\Program Files\Java\jdk-19
mvn test
mvn package -DskipTests
```

### FSM 수동 테스트 순서

1. 의사 앱 회원가입 (병원 + 마스터 의사 `doc-001` 등 선택)
2. 환자 앱 회원가입 (동일 병원/의사)
3. 환자 → 문의 등록
4. 의사 → 문의 탭에서 확인 및 답변
5. 의사 → care_track 작성 (Storage `care-track` bucket)

---

## 11. 다음 세션 시작 시 추천 순서

1. **본 문서** + `MIGRATION_ROADMAP.md` 읽기  
2. **P0:** `billive_schema_draft.sql` → 실 DDL + Gabia DB 적용  
3. **P0:** `cama-doctor` → `api.cama.ai.kr`, Gabia admin 배포 스크립트  
4. **P1:** `application.yml` 시크릿 제거, EB 잔재 정리  
5. **P0:** `cama.ai.kr` DNS + Gabia 컨테이너 첫 배포  
6. (선택) Spring Boot 3 마이그레이션은 **Gabia 운영 안정 후**

---

## 12. Git 상태 참고

- `foundationstem_fsm_client` — Supabase 마이그레이션 다수 **uncommitted** (대화 시작 시점 git status)
- `foundationstem_fsm` — Supabase 마이그레이션 **별도 repo 폴더**, 커밋 여부 확인 필요
- `cama-plus-server` — JDK 17 / Gabia 프로필 / 로컬 스토리지 변경 **커밋 여부 확인 필요**

커밋은 **사용자 요청 시에만** 수행 (user rule).

---

*이 문서는 Cursor Agent 세션(Phase 1 FSM Supabase + Phase 2 Billive Gabia 준비)의 작업을 기준으로 작성되었습니다.*
