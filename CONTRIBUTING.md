# Contributing to Auralis OS (`mehtama1234/auralis-os`)

This guide defines the workflow for human contributors and AI coding agents working in `speech-conferences-2026`.

---

## 1. Plain-Language & Evidence Rules

All documentation, research briefs, and UI copy must follow `AGENTS.md` and `FIRST_PRINCIPLES_GOAL.md`:

1. **Pin Every Source:** Ground all claims, numbers, file paths, and commands in verified repository files or deterministic lab outputs. Never invent citations or metrics.
2. **Respect Epistemic Boundaries:** Keep `review_status: "draft_awaiting_meaning_review"` and `claims_allowed: false` on draft MML synthesis packets until human Meaning Review. Keep `deterministic_zero_gpu` mode clearly labeled.
3. **Zero Clichés & Plain Language:** Open explanations with ordinary words before introducing technical terms. Avoid marketing clichés and circular result-words blocked by the editorial quality gate.
4. **Token-Only CSS in `apps/web/src/`:** Never introduce raw hex colors or inline `style={{...}}` props inside the React studio; use `@mehtama1234/signal-desk-ui` tokens.
5. **Preserve Public Paths:** Do not rename or delete existing HTML files in `publish/` or root redirect files (`index.html`, `course.html`, `trends.html`) required by GitHub Pages or tests.

---

## 2. Development Workflow

1. **Locate the source of truth** using `REPO_MAP.md` before editing generated files.
2. **Backend & SDK edits:**
   - API routers and engines live in `services/api-bff/app/`.
   - Shared schemas live in `packages/audio-schemas/`.
   - Eval rules live in `packages/eval-sdk/auralis_eval/`.
   - Client SDKs and CLI live in `packages/auralis-sdk/` and `packages/auralis-cli/`.
3. **Frontend & Studio edits:**
   - Edit React components in `apps/web/src/`.
   - Rebuild the published studio with `make publish-studio` (runs `scripts/export_web_snapshot.py`, builds `apps/web/`, and copies `apps/web/dist/` into `publish/studio/`).
4. **OpenAPI & MML packets:**
   - Refresh OpenAPI after route changes: `make export-openapi`
   - Validate Why-Ladder packets: `python3 scripts/why_ladder.py validate <packet.json>`

---

## 3. Required Verification Commands

Before opening a pull request or handing off changes, run the full verification suite:

```bash
# Run all 8 Zero-GPU labs + Eval SDK + API BFF + TS SDK + Python SDK + CLI tests
make verify-all

# Run the production stack smoke test
make smoke-prod
```

Individual targets available in `Makefile`:

```bash
make verify-labs      # python3 labs/run_all_labs.py
make test-backend     # python3 -m pytest packages/eval-sdk/tests services/api-bff/tests -v
make test-sdk         # cd packages/auralis-sdk/ts && npm test
make test-python-sdk  # python3 -m pytest packages/auralis-sdk/python/tests -v
make test-cli         # python3 -m pytest packages/auralis-cli/tests -v
```

For static Board Kit site edits, also run:

```bash
python3 scripts/site/check_site.py
python3 scripts/site/clarity_audit.py
```

Confirm `git status` shows no tracked `.env`, `.pytest_cache/`, `__pycache__/`, `node_modules/`, or `*.db-wal` files before committing.
