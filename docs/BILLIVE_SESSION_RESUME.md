# Billive 작업 재개용 — 세션 종합 정리

> **작성일:** 2026-05-31  
> **목적:** FCM 정비 · Gabia 호스팅 의사결정 · 비용 비교 · Dev/Prod 분리까지, **다음 세션에서 바로 이어서 작업**할 수 있도록 한 문서에 모음.  
> **워크스페이스:** `F:\cama_pjt`  
> **상세 로컬 개발:** [`BILLIVE_LOCAL_DEV_HANDOFF.md`](./BILLIVE_LOCAL_DEV_HANDOFF.md)  
> **비IT용 PPT:** [`Billive_Gabia_Hosting_Comparison.pptx`](./Billive_Gabia_Hosting_Comparison.pptx) (재생성: `python docs/generate_billive_gabia_ppt.py`)

---

## 1. 한 줄 요약 (의사결정)

| 항목 | 결정·방향 |
|------|-----------|
| **FCM** | 서비스 **종료 아님**. 레거시 HTTP Send API만 종료 → **Admin SDK(HTTP v1)** 로 코드 정비 **완료** |
| **Gabia 운영** | 컨테이너 호스팅 **2계약이 기본** — **앱 API = 스탠더드**, **배치 = 베이직** |
| **Gabia 1계약** | 콘솔에서 Docker 2개를 띄우는 구조 **아님**. (같은 VM에 JAR 2개는 기술적으로 가능하나 **관리형 분리는 2계약**) |
| **개발 환경** | **당분간 로컬 PC** (`local-gabia` + Docker PG) — Dev 전용 Gabia **불필요** |
| **운영 vs VPS** | **월 비용**은 컨테이너 2계약(5.5만)이 VPS 1대(약 8.9만)보다 **저렴** · VPS는 **자유도↑, 직접 운영↑** |
| **Dev+Prod on VPS 1대** | **가능**(논리 분리)하나 환자 서비스에는 **비권장** — 실수·리소스 공유 리스크 |
| **FSM(Flutter)** | `foundationstem_fsm_client` — **Billive와 무관, 보류** |

---

## 2. 프로젝트 맵

| 프로젝트 | 경로 | 역할 |
|----------|------|------|
| cama-plus-app | `F:\cama_pjt\cama-plus-app` | RN 0.71 환자 앱 |
| cama-plus-server | `F:\cama_pjt\cama-plus-server` | Billive REST API |
| cama-back-batch | `F:\cama_pjt\cama-back-batch` | 스케줄 FCM·트랙 만료·통계 — **로컬 smoke PASS** ([`BATCH_FUNCTION.md`](../cama-back-batch/docs/BATCH_FUNCTION.md)) |
| cama-plus-algo | `F:\cama_pjt\cama-plus-algo` | **레거시 폐기** (트랙 생성 → server Java) |
| foundationstem_fsm_client | `F:\cama_pjt\foundationstem_fsm_client` | Flutter/Supabase — **별도 제품** |

---

## 3. 로컬 개발 (다음 세션 빠른 시작)

```powershell
# 1) DB
cd F:\cama_pjt\cama-plus-server
docker compose -f docker-compose.local.yml up -d

# 2) API (프로필 local-gabia)
powershell -ExecutionPolicy Bypass -File .\scripts\run-local-gabia.ps1

# 3) Metro + 에뮬 (cama-plus-app)
npx react-native start
# adb reverse 8080 8081, AVD CAMA_API33
```

| 항목 | 값 |
|------|-----|
| API | `http://localhost:8080/` |
| Android 에뮬 | `http://10.0.2.2:8080/` |
| PostgreSQL | `:55432`, `cama` / `cama` / `cama_local_dev` |
| 테스트 계정 | `localpatient` / `Test1234!` (full mig 후) |

**데이터 이슈 시:** `scripts/import-from-dev-rds.ps1`, 트랙 빈 data → `scripts/regenerate-local-tracks.ps1`

---

## 4. FCM — 무엇을 했는지

### 4.1 배경

- Google **FCM 서비스는 계속 운영** ([FCM 문서](https://firebase.google.com/docs/cloud-messaging))
- **2024.7 종료:** 레거시 FCM HTTP/XMPP Send API → **Firebase Admin SDK / HTTP v1** 필수
- **Dynamic Links** 종료(2025.8)는 **푸시와 무관**

### 4.2 아키텍처 (현재)

```
cama-back-batch (cron ~1분) ──Admin SDK──► FCM ──► cama-plus-app
cama-plus-server ──로그인 시 firebase_token 저장──► PostgreSQL
cama-plus-app ──@react-native-firebase/messaging + 로컬 알림 표시
```

### 4.3 코드 변경 (이번 세션)

| 영역 | 파일 | 내용 |
|------|------|------|
| **서버** | `cama-plus-server/.../messaging/FcmMessageSender.java` | notification + data, Android 채널, APNs alert, HTTP v1 |
| **서버** | `.../notification/NotificationServiceImpl.java` | `FcmMessageSender` 사용 |
| **서버** | `.../config/FirebaseConfig.java` | `FIREBASE_CREDENTIALS_PATH` / `firebase.credentials-path` |
| **서버** | `application-gabia.yml`, `scripts/gabia.env.example` | Firebase env |
| **서버** | `CommonPushTestRestController.java` | `@Profile("!gabia")` — 운영에서 push/test 비활성 |
| **배치** | `cama-back-batch/.../messaging/FcmMessageSender.java` | 서버와 동일 패턴 |
| **배치** | `.../notification/NotificationServiceImpl.java` | iOS/Android 중복 분기 제거, 단순화 |
| **배치** | `.../config/FirebaseConfig.java` | credentials 경로 env |
| **앱** | `src/utils/infos.ts` | iOS 권한 후 `getToken` |
| **앱** | `src/services/notifications/fcmDisplay.ts` | 백그라운드 중복 알림 방지 헬퍼 |
| **앱** | `index.js`, `src/navigations/index.tsx` | foreground/background/opened 핸들러 |

**빌드 확인:** `cama-plus-server`, `cama-back-batch` 모두 `mvn package -DskipTests` 성공 (Lombok 1.18.34).

### 4.4 Gabia 배포 시 FCM 체크

- [ ] 서비스 계정 JSON → **저장소 커밋 금지**, `FIREBASE_CREDENTIALS_PATH`로 마운트
- [ ] batch·server **동일 Firebase 프로젝트** 사용 여부 확인 (현재 batch/server JSON 경로가 다를 수 있음 — **운영 전 통일**)
- [ ] `POST /api/common/push/test` — `gabia` 프로필에서 비활성 확인

---

## 5. Gabia 호스팅 — 구조 이해

### 5.1 컨테이너 호스팅이란

- [가비아 컨테이너 호스팅](https://webhosting.gabia.com/container/service/): **계정(계약) 1건 = 격리된 환경 1개**
- Java Spring Boot + **PostgreSQL 포함**, SSH/SFTP, SSL 443
- **AWS ECS처럼 “컨테이너 2개 생성” 메뉴는 없음**

### 5.2 Billive 운영 — **기본안: 2계약**

| 계약 | 플랜 | 역할 | RAM(플랜) |
|------|------|------|-----------|
| 1 | **스탠더드** | `cama-plus-server` (API) | 2GB |
| 2 | **베이직** | `cama-back-batch` (스케줄) | 1GB |

- batch는 **HTTP 포트 불필요** — 24/7 JVM + `@Scheduled`
- **DB:** API 쪽 PostgreSQL에 batch도 **같은 URL**로 연결 (batch 계약 DB는 미사용 가능 → **설정 통일**)
- batch 미기동 시: **푸시·트랙 만료·통계 중단**

### 5.3 대안 (참고만)

| 방식 | 설명 |
|------|------|
| 컨테이너 1계약 + JAR 2개 | 같은 격리 환경에서 프로세스 2개 — **가비아 “2계약 분리”와 다름**, RAM 빡빡 |
| batch → server `@EnableScheduling` | JAR 1개 — **리팩터 큼** |
| batch AWS EB 유지 | API만 Gabia — 방화벽·DB 접근 관리 필요 |

---

## 6. 비용 비교 (2026-05-21 이후, VAT 포함 기준)

> 컨테이너: [가비아 인상 공지](https://www.gabia.com/gabia_notice/view.php?seq_no=42501)  
> VPS: [요금 계산기](https://www.gabiacloud.com/service/estimate/) — **VAT 별도**, 아래 VPS는 **VAT 포함 환산**

### 6.1 플랜 단가

| 상품 | 월 (VAT 포함) | 설치비 (1회/계약) |
|------|---------------|-------------------|
| 컨테이너 베이직 | 16,500원 | 11,000원 |
| 컨테이너 스탠더드 | 38,500원 | 11,000원 |
| VPS 2vCPU·4GB (참고) | **약 89,000원** | — |
| VPS 2vCPU·2GB (참고) | **약 55,000원** | — |

### 6.2 운영(Prod)만

| 방식 | 월 | 1년 (서버+설치) |
|------|-----|-----------------|
| **컨테이너 Std + Basic** | **55,000** | **약 68만** (660,000 + 22,000) |
| VPS 2v4g 1대 | 약 89,000 | 약 107만 |

### 6.3 개발 + 운영

| 시나리오 | 월 | 1년 (대략) | 비고 |
|----------|-----|------------|------|
| **Dev=로컬 + Prod=Std+Basic** | **55,000** | **약 68만** | **추천** |
| 컨테이너 4계약 (Dev·Prod 각 2) | 110,000 | 약 136만 | 완전 분리, 비용 최대 |
| Dev Basic×2 + Prod Std+Basic | 88,000 | 약 110만 | Dev 경량 |
| VPS 1대 Dev+Prod 합침 | 약 89,000 | 약 107만 | 저렴하나 **리스크** |
| VPS 2대 (Dev 2v2g + Prod 2v4g) | 약 144,000 | 약 173만 | 가장 안전, 비용 최대 |

### 6.4 VPS 3년 약정 (Gen2, 참고)

| 약정 | 서버 할인 | 이벤트(2026.8까지) | 2v4g 월 환산 예 |
|------|-----------|-------------------|----------------|
| 없음 | 0% | — | 약 89,000 |
| 1년 | 10% | +2개월 무료 | 약 80,000 |
| 2년 | 20% | +3개월 무료 | 약 71,000 |
| 3년 | 30% | +4개월 무료 | 약 62,000 |

컨테이너(55,000/월)는 **관리형 포함**이라 VPS 3년 약정과 비슷해져도 **운영 부담은 컨테이너가 낮음**.

---

## 7. Dev / Prod 분리 전략

### 7.1 추천 (1순위)

```
[개발]  로컬 PC — Docker PG + local-gabia + RN Metro  (추가 호스팅 0원)
[운영]  Gabia — API 스탠더드 + batch 베이직  (55,000원/월)
```

### 7.2 VPS 1대에 Dev+Prod — 가능? 

| | |
|--|--|
| **가능** | DB 이름 분리(`cama_dev`/`cama`), Nginx로 도메인 분리, **batch는 prod 프로필만** |
| **단점** | 설정 실수 → 실환자 영향, CPU/RAM 공유, 보안·백업 격리 약함 |
| **판단** | **스타트업·소량**은 가능 / **환자 서비스 운영**은 Prod **분리** 권장 |

### 7.3 Gabia Dev 서버가 필요할 때

- **베이직 × 2** (Dev API + Dev batch): **33,000원/월**
- 또는 **VPS 2v2g 1대**: **약 55,000원/월**

---

## 8. Gabia 운영 배포 체크리스트 (미완)

### 8.1 인프라

- [ ] Gabia 컨테이너 **스탠더드** (API) + **베이직** (batch) 신청
- [ ] `scripts/gabia.env` 작성 (`gabia.env.example` 참고)
- [ ] AWS RDS → Gabia PostgreSQL 덤프/이관
- [ ] S3/CloudFront 이미지 → `FILE_STORAGE_PATH`
- [ ] `FIREBASE_CREDENTIALS_PATH` 마운트
- [ ] SMTP (비밀번호 찾기 메일)
- [ ] 도메인 `api.cama.ai.kr` 등 확정

### 8.2 애플리케이션

- [ ] API: `java -jar cama-back.jar --spring.profiles.active=gabia`
- [ ] batch: `java -jar cama-batch.jar` + Gabia DB URL·Firebase cred
- [ ] batch → **API와 동일 DB** 연결 확인
- [ ] FCM end-to-end (로그인 → 스케줄 알림 수신)

### 8.3 로컬에서 이어할 작업

- [ ] 변경분 **git commit** (사용자 요청 시)
- [ ] batch/server Firebase **프로젝트·JSON 통일**
- [ ] `qnaAnswerNotification` / `noticeNotification` 서버 연동 (현재 **호출처 없음**)
- [ ] FCM **토큰 갱신** 시 서버 API (현재는 로그인 시만 전송)

---

## 9. 목표 아키텍처 (Gabia)

```mermaid
flowchart TB
  subgraph prod [Gabia 운영]
    APP_STD[컨테이너 스탠더드\n cama-plus-server]
    BATCH_BASIC[컨테이너 베이직\n cama-back-batch]
    GPG[(PostgreSQL\n API DB 사용)]
  end

  subgraph dev [로컬 개발]
    RN[cama-plus-app]
    SRV[local-gabia :8080]
    LPG[(Docker PG :55432)]
  end

  MOBILE[환자 앱] --> APP_STD
  APP_STD --> GPG
  BATCH_BASIC --> GPG
  BATCH_BASIC -->|FCM HTTP v1| MOBILE

  RN --> SRV
  SRV --> LPG
```

---

## 10. 주요 파일·문서索引

| 문서/파일 | 경로 |
|-----------|------|
| **이 문서 (재개용)** | `F:\cama_pjt\docs\BILLIVE_SESSION_RESUME.md` |
| 로컬 개발 상세 | `F:\cama_pjt\docs\BILLIVE_LOCAL_DEV_HANDOFF.md` |
| PPT (비IT) | `F:\cama_pjt\docs\Billive_Gabia_Hosting_Comparison.pptx` |
| PPT 생성 스크립트 | `F:\cama_pjt\docs\generate_billive_gabia_ppt.py` |
| Gabia env 예시 | `cama-plus-server/scripts/gabia.env.example` |
| Gabia API 설정 | `cama-plus-server/src/main/resources/application-gabia.yml` |
| 로컬 API 설정 | `cama-plus-server/src/main/resources/application-local-gabia.yml` |
| 앱 로컬 문서 | `cama-plus-app/docs/LOCAL_DEV.md` |

---

## 11. Git 상태 (2026-05-31 기준)

- FCM·Gabia 관련 변경은 **cama-plus-server, cama-back-batch, cama-plus-app** 등에 **분산**, **커밋은 사용자 요청 시만**
- `foundationstem_fsm_client` 워크스페이스 git status는 **Billive와 별도**

---

## 12. 다음 세션 — 이렇게 시작

1. **이 파일** (`BILLIVE_SESSION_RESUME.md`) + 필요 시 `BILLIVE_LOCAL_DEV_HANDOFF.md` §3 읽기  
2. 로컬 스택 기동 → `localpatient` 로그인 smoke  
3. Gabia 진행 시: **§8 체크리스트**부터 — **Std+Basic 2계약** 신청  
4. 비용·구조 설명 필요 시: **PPT** 공유  
5. FCM 실기기 테스트: batch 로컬 기동 또는 `push/test` (non-gabia 프로필)

---

*Cursor 세션(FCM 정비 · Gabia 2계약·비용·Dev/Prod · PPT) 기준 작성. 요금·정책은 가비아 공식 사이트에서 재확인.*
