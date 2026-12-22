# Security Policy — Auralis OS (`mehtama1234/auralis-os`)

This document outlines the security architecture of **Auralis OS** (`speech-conferences-2026`) and how to report vulnerabilities responsibly.

---

## 1. API Authentication & Request Limits

Configured via immutable `AuralisSettings` in `services/api-bff/app/config.py` and enforced by `AuralisPlatformMiddleware` (`services/api-bff/app/observability.py`):

- **API Key Gate (`AURALIS_API_KEY`):** When configured, protected API routes require a matching `X-API-Key` header and return HTTP `401` on invalid or missing credentials.
- **Rate Limiting (`AURALIS_RATE_LIMIT_RPM`):** Enforces per-client requests-per-minute limits (default `600` RPM) and returns HTTP `429` with CORS headers preserved when exceeded.
- **Audio Payload Cap (`AURALIS_MAX_WAV_BYTES`):** Caps uploaded WAV audio payloads at `10,485,760` bytes (10 MiB) by default to prevent memory exhaustion.
- **CORS Policy (`AURALIS_CORS_ORIGINS`):** Defaults to `*` for local development and should be pinned to explicit allowed origins in hosted environments.

---

## 2. Voice Consent Ledger & Trust Controls

- **Auralis Shield (`/shield`):** Enforces cryptographic voice-consent state (`grant` and `revoke`) backed by SQLite persistence (`services/api-bff/app/db.py`). Revoked voice identities return immediate HTTP `403` enforcement before synthesis or cloning operations proceed.
- **Codec-Shift Deepfake Verification:** Lab 08 (`labs/lab08_evidence_safety_deployment.py`) and the Shield router explicitly track clean vs. codec-shifted false-accept and false-reject rates rather than reporting only clean-audio metrics.

---

## 3. Container & Infrastructure Hardening

- `services/api-bff/Dockerfile` creates a dedicated non-root system user (`auralis`, UID/GID `1000`) and runs Uvicorn as `USER auralis`.
- Writable SQLite state is isolated to `/var/lib/auralis` (mounted as named volume `auralis_sqlite_data` in `services/docker-compose.yml`).
- Kubernetes deployment manifests live in `infra/k8s/auralis-deployment.yaml`, with health probes wired to `/healthz` and `/readyz`.

---

## 4. Secrets, Local State & Epistemic Review Lock

- Never commit `.env`, `.env.*`, API keys, or local SQLite database files (`services/api-bff/auralis_local.db`, `*.db-wal`, `*.db-shm`).
- `.gitignore` excludes environment files, SQLite artifacts, `.speech-cache/`, `.pytest_cache/`, `__pycache__/`, and `node_modules/`.
- Per `AGENTS.md`, draft synthesis packets remain locked at `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` until human Meaning Review is applied via `scripts/apply_meaning_review.py`.

---

## 5. Reporting a Vulnerability

If you find a security vulnerability in the FastAPI BFF, WebSocket gateway, SDKs, CLI, or static site assets:

1. **Do not** disclose exploit details or credentials in a public GitHub issue.
2. Submit a private report via GitHub Security Advisories on `mehtama1234/speech-conferences-2026`.
3. Include the affected file path, minimal reproduction steps, and impact summary. Maintainers will respond and coordinate remediation before public release.
