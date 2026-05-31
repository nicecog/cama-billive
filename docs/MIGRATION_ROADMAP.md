# FoundationStem / Billive 마이그레이션 로드맵

> **상세 작업 현황(재시작용):** [PROJECT_MIGRATION_STATUS.md](./PROJECT_MIGRATION_STATUS.md)

순서: **Phase 1 (FoundationStem)** → **Phase 2 (Billive/cama)**

---

## Phase 1 — FoundationStem (Supabase + Flutter)

### 완료

| 항목 | 상태 |
|------|------|
| 환자 앱 `foundationstem_fsm_client` → Supabase | ✅ |
| Supabase 스키마 (hospital, doctor, client, ask, care_track 등) | ✅ |
| 의사 앱 `foundationstem_fsm` → Supabase | ✅ |
| `doctor_user` 테이블 (Auth UID ↔ 마스터 `doctor_id` 연결) | ✅ |
| `care_track.author_id` + Storage bucket `care-track` | ✅ |
| RLS: 담당 의사 문의 조회/답변 | ✅ |

### 아키텍처

- **DB / Auth / Realtime / Storage**: Supabase Cloud (`yyhlaxknbyaarxkxwywg`)
- **Gabia**: Phase 1에서는 선택(랜딩/도메인만). API는 Supabase 직접 호출

### 의사 앱 회원가입 흐름

1. Supabase Auth로 계정 생성
2. `doctor_user`에 마스터 `doctor`(예: `doc-001`)와 연결
3. 환자가 문의 시 `ask.doctor_id` = 마스터 ID → RLS로 해당 의사만 조회

> 기존 Firebase 의사 앱은 `ask.doctor_id == auth.uid`로 필터했으나, 환자 앱은 마스터 ID를 저장하므로 **Supabase에서 수정됨**.

### 로컬 실행

```bash
# 환자 앱
cd foundationstem_fsm_client
flutter pub get
flutter run

# 의사 앱
cd foundationstem_fsm
flutter pub get
flutter run
```

키는 `lib/core/supabase/supabase_options.dart` 또는 `--dart-define=SUPABASE_URL=...`.

### Phase 1 남은 선택 과제

- [ ] 의사 관리 웹 MVP (React/Flutter Web, Supabase 직접)
- [ ] Gabia 도메인 + SSL (FSM 랜딩)
- [ ] Firebase `cama-v2` 데이터 이전 (AWS/Firebase 접근 시)

---

## Phase 2 — Billive (Gabia + Spring + React)

### 현재 스택 (AWS)

| 구성 | 경로/엔드포인트 |
|------|----------------|
| API | `cama-plus-server` → `api.billive.me` |
| Admin Web | `cama-doctor` → S3 + CloudFront |
| DB | RDS Postgres `cama` |
| 이미지 | S3 `cama-images` + CloudFront |

### 목표 (Gabia)

- **API**: Gabia gCloud JAVA (참고: `cama_loreal_v2/server`, port 8080, Flyway)
- **Admin**: Gabia 정적 호스팅 또는 동일 서버 Nginx
- **DB**: Gabia MySQL 또는 외부 Postgres (RDS 덤프 없으면 greenfield)
- **이미지**: Gabia 스토리지 또는 S3 호환

### Phase 2 작업 순서

1. **DDL 역공학** — `cama-plus-server/scripts/extract_mybatis_schema.ps1` 실행
2. **스키마 검토** — `cama-plus-server/docs/billive_schema_draft.sql` 수동 보완
3. **Spring 설정** — `application.yml` Gabia DB/S3 URL 교체 (시크릿은 env)
4. **React admin** — `REACT_APP_API_URL` Gabia API로 변경
5. **Flyway 마이그레이션** — `cama_loreal_v2` 패턴 복제
6. **데이터** — AWS 없으면 시드 + 수동 입력

### AWS 데이터 없을 때

- MyBatis XML + Java Entity로 테이블 구조 추론
- 빈 DB + 관리자 웹에서 병원/의사/콘텐츠 재등록

---

## 프로젝트 맵

```
F:/cama_pjt/
├── foundationstem_fsm_client/   # 환자 Flutter (Supabase) ✅
├── foundationstem_fsm/          # 의사 Flutter (Supabase) ✅
├── foundationstem_fsm_client/supabase/  # 공유 SQL 마이그레이션
├── cama-plus-server/            # Billive API (Phase 2)
├── cama-doctor/                 # Billive Admin (Phase 2)
└── cama_loreal_v2/server/       # Gabia Spring 템플릿
```
