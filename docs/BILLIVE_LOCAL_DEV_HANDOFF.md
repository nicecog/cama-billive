# Billive 로컬 개발 · Gabia 이전 — 작업 인계 문서

> **목적:** `cama-plus-app` + `cama-plus-server` 로컬 스택을 Gabia 배포 전에 검증한 내용을 다음 작업 시 참고하기 위한 세부 정리.  
> **최종 정리일:** 2026-05-31  
> **워크스페이스:** `F:\cama_pjt`  
> **재개용 요약 (FCM·Gabia 비용·Dev/Prod):** [`BILLIVE_SESSION_RESUME.md`](./BILLIVE_SESSION_RESUME.md)

---

## 1. 프로젝트 구성

| 프로젝트 | 경로 | 역할 | 현재 상태 |
|----------|------|------|-----------|
| **cama-plus-app** | `F:\cama_pjt\cama-plus-app` | 환자용 React Native 0.71.1 | **로컬 개발 중** (`stage = LOCAL`) |
| **cama-plus-server** | `F:\cama_pjt\cama-plus-server` | Billive REST API (Spring Boot 2.5.15, JDK 17) | **local-gabia** 로 로컬 검증 |
| **foundationstem_fsm_client** | `F:\cama_pjt\foundationstem_fsm_client` | Flutter + Supabase 환자 앱 | **보류** (Billive와 DB/API 무관) |
| **cama-back-batch** | `F:\cama_pjt\cama-back-batch` | 스케줄 FCM 푸시·트랙 만료·통계 | AWS EB, Gabia 계획 미포함 |
| **cama-plus-algo** | `F:\cama_pjt\cama-plus-algo` | 레거시 Flask 트랙 생성 | **폐기** → 서버 Java로 대체 |

**제품 분리:** FSM(Flutter/Supabase)과 Billive(RN/Spring/RDS)는 **코드·DB 연동 없음**.

---

## 2. 로컬 인프라 요약

| 항목 | 값 |
|------|-----|
| PostgreSQL | Docker `cama-local-postgres` (`postgres:15-alpine`) |
| DB 포트 | **55432** → 컨테이너 5432 |
| DB명/유저/비밀번호 | `cama` / `cama` / `cama_local_dev` |
| API 서버 | `http://localhost:8080/` (프로필 `local-gabia`) |
| Android 에뮬 API | `http://10.0.2.2:8080/` (`stage.ts`) |
| Metro | `:8081` |
| AVD | **CAMA_API33** (Android 13) |
| 파일 저장 | `./data/cama-files` (S3 대신 로컬 디스크) |
| 파일 URL | `http://localhost:8080/files/...` |

**compose:** `cama-plus-server/docker-compose.local.yml`

```powershell
cd F:\cama_pjt\cama-plus-server
docker compose -f docker-compose.local.yml up -d
```

---

## 3. 빠른 시작 (다음 작업 시)

### 3.1 최초 1회

```powershell
cd F:\cama_pjt\cama-plus-server
powershell -ExecutionPolicy Bypass -File .\scripts\local-dev-setup.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\apply-local-schema.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\import-from-dev-rds.ps1
```

### 3.2 매일 개발

**터미널 1 — 서버**

```powershell
cd F:\cama_pjt\cama-plus-server
powershell -ExecutionPolicy Bypass -File .\scripts\run-local-gabia.ps1
# 확인: http://localhost:8080/ → cama-back
```

**터미널 2 — Metro**

```powershell
cd F:\cama_pjt\cama-plus-app
npx react-native start
```

**터미널 3 — 에뮬레이터 + 앱**

```powershell
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
$env:PATH = "$env:ANDROID_HOME\platform-tools;$env:ANDROID_HOME\emulator;$env:PATH"

# 에뮬 cold boot (필요 시)
emulator -avd CAMA_API33 -no-snapshot-load

adb wait-for-device
adb reverse tcp:8080 tcp:8080
adb reverse tcp:8081 tcp:8081

cd F:\cama_pjt\cama-plus-app
npx react-native run-android --no-packager
```

### 3.3 스모크 테스트

```powershell
cd F:\cama_pjt\cama-plus-app
powershell -ExecutionPolicy Bypass -File .\scripts\run-local-stack.ps1
```

---

## 4. 앱 설정 (`cama-plus-app`)

**파일:** `src/config/stage.ts`

```typescript
export const currentStage: Stage = 'LOCAL';
```

| Stage | API Base |
|-------|----------|
| LOCAL (Android emu) | `http://10.0.2.2:8080/` |
| LOCAL (iOS) | `http://localhost:8080/` |
| DEV | `https://dev-api.camaplus.me/` |
| PROD | `https://api.camaplus.me/` |

**WebView(건강코칭/웰빙):** LOCAL에서도 **PROD CloudFront** admin URL 사용 (로컬 admin SPA 없음).

**인증:** UI는 **ID/PW** (`LoginCredentialsScreen`). PASS(Iamport) 코드는 남아 있으나 화면에서 미사용.

---

## 5. 서버 프로필 (`cama-plus-server`)

| 프로필 | 용도 |
|--------|------|
| `local-gabia` | 로컬 PC, Gabia와 동일 가정 (env, 로컬 파일, Docker PG) |
| `gabia` | Gabia 컨테이너 운영 (`scripts/gabia.env.example`) |
| `local` / `prd` | 레거시 AWS RDS (하드코딩 yml — **Gabia 배포 금지**) |

**로컬 env:** `scripts/local-gabia.env`  
**Gabia 템플릿:** `scripts/gabia.env.example`

**실행:**

```powershell
java -jar target/cama-back-1.0-SNAPSHOT.jar --spring.profiles.active=local-gabia
# 또는 run-local-gabia.ps1
```

---

## 6. DB · dev RDS mig

### 6.1 스크립트

**`cama-plus-server/scripts/import-from-dev-rds.ps1`**

| 모드 | 실행 | 동작 |
|------|------|------|
| **전체 (기본)** | `import-from-dev-rds.ps1` | public 스키마 **42테이블** 전체 truncate → dev RDS data-only import |
| **참조만** | `-ReferenceOnly` | 병원·질환·콘텐츠·코칭 마스터만, `account`/`track_service` 등 유지 |

**소스:** `cama-dev.cqa5tfc6wvv8.ap-northeast-2.rds.amazonaws.com` / `maca` / `cama`  
**비밀번호:** `$env:CAMA_DEV_DB_PASSWORD` 또는 `application.yml` 기본값

**필수:** PostgreSQL 17 client (`C:\Program Files\PostgreSQL\17\bin\pg_dump.exe`), Docker healthy

### 6.2 UTF-8 import 수정 (중요)

**문제:** PowerShell `Get-Content` → `docker exec -i psql` 파이프 시 한글이 `??????`로 깨짐.

**해결 (스크립트 반영됨):**

1. dump 파일은 `pg_dump --encoding=UTF8`
2. import는 **`docker cp` + 컨테이너 내 `psql -f`**
3. wrapper SQL은 `Write-Utf8NoBom` (BOM 없는 UTF-8)
4. pg_dump 17 전용 구문 제거: `transaction_timeout`, `\restrict`, `\unrestrict`

**재현 증상:** 병원 검색 화면 `??????`, `중앙` 검색 불가 → mig 재실행 후 해결.

### 6.3 mig 후 로컬 row count (dev 동일 기준)

| 테이블 | 건수 |
|--------|------|
| cm_hospital | 15 |
| cm_contents | 461 |
| coaching_question_info | 487 |
| coaching_question_detail_info | 277 |
| track_service | 175 |
| account | 35 |
| hospital_service | 40 |
| sys_code_det | 396 |

**주의:** full mig 시 **로컬 테스트 계정 전부 덮어씀** → smoke 또는 재가입 필요.

### 6.4 병원 `is_enabled` (로컬 검색용)

dev RDS는 **중앙대학교병원(seq=1)만** `is_enabled=true`. 로컬 검색 테스트를 위해 수동 활성화한 이력:

```sql
UPDATE cm_hospital SET is_enabled = true WHERE seq IN (1, 4);
-- 1: 중앙대학교병원, 4: 서울대학교병원
```

### 6.5 기타 데이터 스크립트

| 스크립트 | 용도 |
|----------|------|
| `import-hospital-diseases-from-prod.ps1` | prod API → `hp_disease*` (초기 로컬 질환 비어 있을 때) |
| `regenerate-local-tracks.ps1` | 빈 `track_service.data` 취소 후 webview API로 재신청 |
| `patch-local-schema-drift.ps1` | 스키마 drift + hospital seed |
| `docs/cama_local_hospital_seed.sql` | 로컬 병원 2곳 seed (mig 이전용) |

---

## 7. 테스트 계정

### 7.1 smoke / 로컬 개발용 (full mig 후 재생성)

| 항목 | 값 |
|------|-----|
| loginId | `localpatient` |
| password | `Test1234!` |
| 생성 | `cama-plus-app/scripts/smoke-test-mobile-api.ps1` → `POST /api/account/general` |

### 7.2 삭제된 계정 (mig 전 사용)

| loginId | 비고 |
|---------|------|
| `vmtest01` | full dev mig로 제거됨 |
| `happycog` | 동일 |

### 7.3 dev RDS 계정

대부분 **PASS/DEFAULT** (`impUid` 기반). ID/PW 로그인은 `sign_type=GENERAL` 계정만 가능. dev `account` 35건 중 GENERAL은 거의 없을 수 있음.

---

## 8. 검증 완료 기능 (앱 E2E)

| 기능 | API / 비고 | 상태 |
|------|------------|------|
| ID/PW 회원가입 | `POST /api/account/patient/register` 등 | ✅ |
| ID/PW 로그인 | `POST /api/auth` (`principal`, `credentials`) | ✅ |
| 병원 목록·검색 | `GET /api/hospital/list`, 클라이언트 `includes` 필터 | ✅ (한글 mig 후) |
| 병원/의사 선택 | `POST /api/hospital/service/apply` | ✅ |
| 암정보 가이드 신청 | `POST /api/track/service` | ✅ |
| 메인 화면 (가이드 적용 후) | `GET /api/track/service`, `POST .../info`, `.../done` | ✅ |
| 건강코칭 진도 API | `POST /api/coaching/service/getCoachingProgressList` | ✅ |
| 콘텐츠 목록 | `GET /api/contents/list` | ✅ |
| 인앱 알림 목록 | `GET /api/notification/recent` | ✅ |

**미검증 / 부분 실패 (smoke 기준):**

- `GET /api/track/service/check` — 신규 계정·병원 미설정 시 400
- `GET /api/schedule/monthly` — 조건에 따라 500 가능
- PASS(Iamport) 로그인 — UI 미연결
- FCM 실제 푸시 수신 — batch 미기동 시 없음

---

## 9. 해결한 주요 이슈

### 9.1 암정보 가이드 신청 500

- **원인:** 로컬 `cm_contents` 0건 → 트랙 응답 null → `TrackRestController` NPE
- **조치:**
  - `TrackRestController`: `"200".equals(rsp != null ? rsp.getCode() : null)`
  - `CareTrackServiceImpl`: local 프로필 fallback 트랙
  - dev RDS mig로 콘텐츠 461건 확보

### 9.2 메인 화면 Network Error 500

- **원인:** `POST /api/track/service/done` 에서 일차별 콘텐츠 0건일 때 **0으로 나누기**
- **조치:** `TrackRestController` — `trackSize == 0` 이면 progress 0
- **데이터:** mig 이전에 생성된 `track_service.data`가 전부 `[]` → `regenerate-local-tracks.ps1`로 재생성

### 9.3 병원명 `??????` · 중앙 검색 안 됨

- **원인:** mig import UTF-8 깨짐
- **조치:** `import-from-dev-rds.ps1` docker cp 방식 + full mig 재실행

### 9.4 한글 입력 (에뮬레이터)

- `textInputProps.ts`, `SignUpStep`, `AuthTextField` 등 `lang="ko-KR"` 등 적용 (이전 세션)
- 병원 필터 stale state 버그 수정 (`SignUpStep/index.tsx`)

### 9.5 PowerShell API 테스트 시 주의

- 로그인 응답 토큰 필드: **`response.apiToken`** (not `token`)
- Auth body: `principal` / `credentials` (not `loginId` / `password`)

---

## 10. 서버 코드 변경 (uncommitted 가능 — 확인 필요)

| 파일 | 변경 요약 |
|------|-----------|
| `TrackRestController.java` | null-safe track response code; `/done` divide-by-zero 방어 |
| `CareTrackServiceImpl.java` | local fallback track when no contents |

배포 전 `mvn package` 후 `run-local-gabia.ps1`로 재기동.

---

## 11. 스크립트 인덱스

### cama-plus-server/scripts

| 파일 | 설명 |
|------|------|
| `run-local-gabia.ps1` | local-gabia 서버 기동 |
| `import-from-dev-rds.ps1` | dev RDS → 로컬 PG (full / -ReferenceOnly) |
| `regenerate-local-tracks.ps1` | 빈 track data 재생성 (webview API) |
| `import-hospital-diseases-from-prod.ps1` | prod API → hp_disease |
| `patch-local-schema-drift.ps1` | 스키마 패치 + seed |
| `apply-local-schema.ps1` | 초기 스키마 |
| `local-dev-setup.ps1` | JDK/Docker/빌드 |
| `smoke-test-local.ps1` | 서버 smoke |
| `run-all-local-tests.ps1` | 통합 테스트 |
| `test-main-apis.ps1` | 메인 API 수동 테스트 |
| `test-track-apis.ps1` | 트랙 API 수동 테스트 |
| `test-hospital-search.ps1` | 병원 목록·검색 API |
| `check-track-applied.ps1` | 트랙 신청 정보 확인 |

### cama-plus-app/scripts

| 파일 | 설명 |
|------|------|
| `run-local-stack.ps1` | 서버 확인 + mobile smoke |
| `smoke-test-mobile-api.ps1` | 앱 호출 API smoke |

---

## 12. Gabia 이전 — 현재 위치

### 준비됨

- `application-gabia.yml`, `application-local-gabia.yml`
- 로컬 디스크 스토리지, env 기반 시크릿
- JDK 17, 로컬 E2E 검증 플로우
- dev RDS와 동일 스키마·참조 데이터 검증 경험

### 아직 필요

| 항목 | 설명 |
|------|------|
| Gabia PostgreSQL | AWS RDS → Gabia DB 덤프/이관 스크립트 |
| 이미지 파일 | S3/CloudFront → Gabia `FILE_STORAGE_PATH` |
| 시크릿 | yml 하드코딩 제거, Firebase JSON 외부화 |
| SMTP | 환자 비밀번호 찾기 메일 (`gabia.yml`) |
| **cama-back-batch** | Gabia **스탠더드(API) + 베이직(batch) 2계약** (기본안, §12.1) |
| 도메인 | `api.cama.ai.kr` vs `camaplus.me` 정리 |
| Dockerfile/CI | repo에 Gabia 배포 자동화 없음 |

**운영 실행 (문서 기준):**

```bash
java -jar cama-back-1.0-SNAPSHOT.jar --spring.profiles.active=gabia
# env: scripts/gabia.env.example 참고
```

### 12.1 batch — Gabia 기본안: 컨테이너 2계약

| 방식 | 설명 |
|------|------|
| **기본(운영)** | Gabia 컨테이너 **2계약** — API **스탠더드** + batch **베이직**, 동일 PostgreSQL(URL 통일) |
| **단일 계약** | 같은 격리 환경에서 JAR 2개 — 가비아 콘솔 “2컨테이너”가 아님, RAM 여유 필요 |
| **단일 JAR(장기)** | `@EnableScheduling`으로 batch 잡을 server에 합침 — 리팩터 큼 |
| **EB 유지** | API만 Gabia, batch는 AWS EB + Gabia DB (방화벽·자격증명 관리) |

**정리:** API만 올리고 batch를 빼면 **푸시·트랙 만료·통계가 멈춤**. 비용·Dev/Prod 비교는 [`BILLIVE_SESSION_RESUME.md`](./BILLIVE_SESSION_RESUME.md) §6.

---

## 13. Firebase 푸시 · batch · algo

> FCM 서비스는 종료되지 않음. 레거시 **HTTP/XMPP Send API**만 종료 → **Admin SDK(HTTP v1)** 사용.

### 13.1 앱 (`cama-plus-app`)

- `@react-native-firebase/messaging` + `react-native-push-notification`
- 로그인/가입 시 `firebase: { token, platform, device }` → 서버 저장 (`generateFirebaseInfo` — iOS 권한 후 `getToken`)
- **포그라운드:** `data` → 로컬 알림 (`fcmDisplay.ts`)
- **백그라운드/종료:** 서버가 `notification`+`data`내면 OS 표시; **data-only**일 때만 로컬 알림 (`index.js`)
- 탭 시: `onNotificationOpenedApp` / `getInitialNotification` (로그, 딥링크 확장 여지)
- 로그아웃: `PUT /api/account/firebase/init`

### 13.2 서버 (`cama-plus-server`)

- `firebase-admin` → `FcmMessageSender` (notification + data, Android `cama-plus-notification` 채널, APNs alert)
- `firebase.credentials-path` / env `FIREBASE_CREDENTIALS_PATH` (Gabia)
- `POST /api/common/push/test` — **`gabia` 프로필에서 비활성** (`@Profile("!gabia")`)
- `qnaAnswerNotification` / `noticeNotification` — **호출처 없음** (미연동)

### 13.3 `cama-back-batch` (필수 인프라)

- 동일 `FcmMessageSender` 패턴 (HTTP v1)
- Spring Boot 스케줄러, **동일 PostgreSQL**
- **매 1분:** 일정 알림 (약/병원/기타/멘탈)
- **일 1회:** 가이드 독려, 종료 D-3/D-1, 코칭(수면/식이/활동/운동)
- **01:00:** 만료 `track_service` → CANCEL
- **23:00:** 계정 통계
- Gabia: **12.1** 참고 — EB 유지 또는 단일/이중 컨테이너

### 13.4 `cama-plus-algo` (레거시)

- Flask `POST /GenerateTrack` @ EC2 `3.35.141.222:5000`
- **2025.05.26~** 서버에서 HTTP 호출 **삭제**
- 트랙 생성 = `CareTrackServiceImpl.java` (우선순위 1~5 + 일반암, Java)
- **Gabia/로컬 모두 algo VM 불필요**

### 13.5 푸시 채널 변경 시

| 대안 | 영향 |
|------|------|
| FCM 유지 | 앱·batch 최소 변경 (권장 단기) |
| OneSignal 등 | 앱 SDK + 서버 발송 + **batch 전면 재작성** |
| 인앱만 | 스케줄/가이드 리마인더 **소실** |

---

## 14. 아키텍처 다이어그램

```mermaid
flowchart TB
  subgraph dev_pc [로컬 PC]
    APP[cama-plus-app]
    SRV[cama-plus-server local-gabia]
    PG[(Docker PG :55432)]
  end

  subgraph aws_legacy [AWS 레거시]
    DEV_RDS[(cama-dev RDS)]
    BATCH[cama-back-batch EB]
    ALGO[cama-plus-algo EC2 - unused]
  end

  subgraph gabia_target [Gabia 목표]
    GAPI[api.cama.ai.kr gabia profile]
    GPG[(Gabia PostgreSQL)]
  end

  APP -->|10.0.2.2:8080| SRV
  SRV --> PG
  import[import-from-dev-rds.ps1] --> DEV_RDS
  import --> PG
  SRV -.-> GAPI
  GAPI -.-> GPG
  BATCH --> DEV_RDS
  BATCH -->|FCM| APP
```

---

## 15. 다음 작업 TODO

### 즉시 (로컬 개발 이어가기)

- [ ] `docker compose up` + `run-local-gabia.ps1` + Metro + 에뮬
- [ ] `localpatient` / `Test1234!` 로그인 또는 재가입
- [ ] full mig 후에는 `import-from-dev-rds.ps1` 한 번 더 실행 여부 결정
- [ ] 트랙 빈 data 계정 있으면 `regenerate-local-tracks.ps1`

### Gabia

- [ ] `gabia.env` 작성 및 스테이징 배포
- [ ] RDS/파일 마이그레이션
- [ ] batch: 단일 컨테이너(2 JAR) vs 컨테이너 2개 결정
- [ ] `FIREBASE_CREDENTIALS_PATH` 마운트 (JSON 커밋 금지)

### 앱

- [ ] `stage` → DEV/PROD 전환 시 URL 확인
- [ ] 서버 `POST /api/auth` email vs loginId 정합 (문서: `PATIENT_IDPW_AUTH.md`)
- [ ] RN 업그레이드 (`LOCAL_DEV.md` 로드맵)

### FSM (별도)

- [ ] Flutter 앱은 Supabase 경로 유지 시 Billive stack과 병행 개발만

---

## 16. 관련 문서

| 문서 | 경로 |
|------|------|
| 앱 로컬 개발 요약 | `cama-plus-app/docs/LOCAL_DEV.md` |
| 환자 ID/PW 인증 | `cama-plus-app/docs/PATIENT_IDPW_AUTH.md` |
| DB 스키마 | `cama-plus-server/docs/cama_schema.sql` |
| Gabia env 예시 | `cama-plus-server/scripts/gabia.env.example` |
| Supabase (FSM) | `docs/SUPABASE_SETUP.md` |

---

## 17. 연락·환경 메모

- **Windows** 개발 PC, PowerShell 5.1+
- **PostgreSQL 17** Windows client (`pg_dump`/`psql`) — mig 스크립트용
- 포트 **8080** 충돌 시 `stop-pemhttpd.ps1` (PEMHTTPD)
- 에뮬레이터 locale: `ko-KR` 권장 (한글 입력)
- 로그: `adb logcat -s ReactNativeJS:I` → `[cama-api] stage= LOCAL baseURL= ...`

---

*이 문서는 Cursor 세션(로컬 Billive 스택 구축·dev mig·에뮬 검증) 기준으로 작성되었습니다. 코드/DB가 변경되면 스크립트·row count·계정 정보를 다시 확인하세요.*
