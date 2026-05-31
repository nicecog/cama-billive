# Cama Billive (Gabia migration)

Billive stack managed under [nicecog](https://github.com/nicecog) — separate from the original `foundationstem-fsm/*` repositories.

## Projects

| Directory | Role |
|-----------|------|
| `cama-plus-server` | Spring REST API |
| `cama-back-batch` | Scheduled FCM, track expiry, statistics |
| `cama-plus-app` | React Native patient app |
| `docs` | Migration / Gabia hosting handoff docs |

## Local dev (summary)

- PostgreSQL: Docker `cama-local-postgres` on port `55432`
- API: `cama-plus-server` profile `local-gabia` → `:8080`
- Batch: `cama-back-batch` profile `local-gabia` → `:8082`, FCM dry-run enabled by default

See `docs/BILLIVE_LOCAL_DEV_HANDOFF.md` and `cama-back-batch/docs/BATCH_FUNCTION.md`.

## Credentials

Firebase Admin SDK JSON, AWS keys, and `gabia.env` are **not** in this repo. Copy from secure storage and set:

- Server/batch: `FIREBASE_CREDENTIALS_PATH` or `firebase.credentials-path`
- Gabia deploy: `scripts/gabia.env.example` → `gabia.env`

## Origin

Copied from `F:\cama_pjt\` working copies. Original remotes (`foundationstem-fsm/*`) are unchanged.
