# Booktimes implementation status

1 December 2026 — first source milestone, organized for GitHub.

## Repository and code organization

Canonical repository: https://github.com/Karthikraja-P/Booktimes

Source is grouped into `frontend/`, `backend/`, `docs/` and `scripts/`. Frontend feature views, API client, styles and types have separate files. Backend endpoints, authorization, request models, business services, record persistence and asset storage are separated. See `CODE_MAP.md` for exact editing locations. `AGENTS.md` records the user's preference to push completed changes to this repository.

## Latest verification after organization

- Frontend TypeScript check passed.
- Next.js production build passed for `/` and `/studio`.
- All 14 backend business-rule tests passed after import changes.
- Python syntax compilation passed.
- The full HTTP integration test remains skipped: FastAPI/Pillow/httpx are not installed in this environment.
- Browser behavior and live payments/shipping remain unverified. A successful frontend build does not establish a working full-stack runtime.
- `frontend/package-lock.json` is now included; GitHub checks run frontend and backend validation on pushes and pull requests.

## Current user decision

OpenAI image processing is manual in the user's ChatGPT conversation. The app collects inputs and manages the studio queue and preview approval. It does not call an image API or log into ChatGPT.

## Implemented source

| Area | Status |
| --- | --- |
| Storefront and six collections | Next.js/React source complete; concept covers |
| Personalization wizard | Name, pronouns, language, style, dedication, photo, consent |
| Drafts and preview requests | FastAPI routes, persisted records, job deduplication |
| Manual studio | Authorized download, prompt, task start and result upload |
| Customer review | Polling, browser resume, exact-result approval |
| Storage | Local/SQLite and configurable existing DynamoDB/private S3 adapters |
| Payments and shipping | PhonePe/Shiprocket selected; integrations pending |
| Whole-book/PDF production | Pending real assets and next milestone |

## Original milestone verification (30 November)

- Python syntax compilation passed for all API and test source files.
- 14 business/security/storage tests passed, including concurrent request deduplication, persistence across repository recreation, cross-customer access denial, exact-result approval, optimistic concurrency and storage path traversal protection.
- One HTTP integration scenario was skipped because FastAPI, Pillow and httpx are unavailable in the execution environment. Its runnable test is included.
- Next.js typecheck/build and browser validation were not executed: npm registry access failed with EACCES; dependencies could not be installed.
- Docker Compose was not launched: the Docker engine is not running in the execution environment.
- No real customer photos, provider calls, live AWS writes, payment/shipping calls or deployment were used.

The source is an implementation starting point, not a verified production release. Follow README setup in an environment with package access and Docker, then complete HTTP and browser checks before using real customer photos.
