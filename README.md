# Booktimes — implementation milestone 1

Canonical repository: https://github.com/Karthikraja-P/Booktimes

## Find and edit the code

- `frontend/`: Next.js website, feature views, shared components and styles.
- `backend/`: FastAPI endpoints, models, services, repositories, private storage and tests.
- `docs/CODE_MAP.md`: exact files to edit for each feature.
- `scripts/`: PowerShell launch commands.
- `docs/IMPLEMENTATION_STATUS.md`: validation results and remaining work.

On Windows, open the root folder in VS Code and run `./scripts/start-backend.ps1` and `./scripts/start-frontend.ps1` in separate terminals. Set `ADMIN_TOKEN` in the backend terminal before starting it to use the manual studio. Completed code changes are committed and pushed to this repository per the user's standing preference.

A separate Next.js + TypeScript storefront and FastAPI backend. Current workflow:

**Choose a book → enter details → authorize/upload a photo → request a character preview → studio manually processes it in ChatGPT → studio uploads result → customer approves that exact revision.**

No photographs are sent to OpenAI automatically. No API charges, payment requests, shipping requests, or AWS resource creation occur in manual mode. The optional worker entry point deliberately refuses automatic provider settings.

## Start locally

For the AWS Lambda + DynamoDB + private S3 deployment, follow [infra/aws/README.md](infra/aws/README.md). The deployment template and script are separate from local Docker development. Set `frontend/.env.local` to the deployed API URL to connect localhost:3001 to AWS.

Install Docker with a running engine, then from this directory:

```sh
cp .env.example .env
# Set ADMIN_TOKEN to a securely generated random string of at least 32 characters.
docker compose up --build
```

Open http://localhost:3001. The private studio is at http://localhost:3001/studio. The API is accessible only inside the Compose network. Local uploads and SQLite live in the persistent `booktimes-data` volume; neither is in a public frontend directory.

For separate development: Python 3.12+, Node 24; install `backend/requirements-dev.txt` into a virtual environment, run `uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload` from `backend`, and `npm install && npm run dev` from `frontend`. Set backend environment variables from `.env`; for this setup use local `SQLITE_PATH`/`ASSET_ROOT` and frontend `INTERNAL_API_URL=http://127.0.0.1:8001`. Environment variables must be loaded by your shell/process manager; this app does not auto-read `.env` outside Compose.

## What is implemented

- Responsive playful storefront, six thematic collections, filtering, English/Tamil catalogue titles and core personalization labels.
- Concept catalogue: ABC book available for the preview workflow; other titles explicitly marked coming soon. Covers are CSS concepts, not final book artwork.
- Child name, pronouns, language, initial realistic/semi-realistic style choices, dedication, reference upload and guardian consent.
- Validated JPEG/PNG uploads; 4 MB limit, minimum dimensions, EXIF orientation correction and metadata stripping. Face suitability is a manual check.
- Browser-scoped private sessions; protected asset access; server-persisted drafts and idempotent durable preview tasks.
- Manual studio: token access, queue, private photo download, copyable ChatGPT instructions, task start, reviewed-result upload.
- Customer status polling, resume in the same browser, preview display and immutable-result approval.
- Version-checked state updates, SQLite schema migration, existing DynamoDB adapter, local/private S3 asset adapter.
- Customer deletion of their drafts and assets; input errors, no raw photographs or payloads in logs.

## Manual studio workflow

1. Customer creates a preview request. It remains queued until a studio operator starts it.
2. Open `/studio` and enter `ADMIN_TOKEN`. The token remains only in browser memory.
3. Start a task, download the authorized reference and copy its instructions.
4. In your own ChatGPT conversation, attach that reference and run the image-editing request. Review face, age, hair and skin tone. The app does not access your ChatGPT account.
5. Upload the reviewed JPEG/PNG result. The customer sees it on their story page and can approve that revision.
6. Full-page composition and print PDF production are the next implementation milestone. Character approval does not represent approval of a complete book.

Downloads from the studio create local copies outside app-managed storage. Operators must delete those local copies and ChatGPT artifacts according to the eventual retention policy. Deleting app data cannot delete external manual copies.

## Existing AWS database and storage

Default local development uses SQLite so existing production data is not touched. To use existing AWS infrastructure, configure `REPOSITORY=dynamodb`, `DYNAMODB_TABLE`, `AWS_REGION`, `ASSET_STORAGE=s3`, `S3_BUCKET`, and `S3_PREFIX`. Use an AWS runtime role or normal AWS credential chain. Do not put keys in source.

The DynamoDB adapter expects a string partition key named `id`, no sort key; all keys begin `BOOKTIMES#`, and each record has `app=booktimes`. If the existing table differs, adapt its key schema first. No tables, indexes, buckets, policies or migrations are applied to AWS automatically. MVP listing uses paginated scans; add dedicated indexes and restricted IAM before scaling. The bucket must have public access blocked, HTTPS-only access and a dedicated Booktimes prefix. S3 objects are server-side encrypted and served through the authorized backend.

## Verification

```sh
cd backend
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
cd ../frontend
npm install
npm run typecheck
npm run build
```

The domain suite runs with Python standard library alone. HTTP integration tests skip explicitly when FastAPI/Pillow/httpx are absent.

## Remaining work before launch

- Real book story, template artwork, identity/style reference, page masks, text placements, approved English/Tamil copy and fonts.
- Character correction requests and revision history; approved-character-to-page workflow; full book approval; PDF generation and print preflight.
- Remaining personalization levels: age/nickname/favourite colour, multiple people, custom story inputs. More illustration styles remain quality-gated.
- Account authentication and recovery. Current seven-day browser session is for private development, not a customer account. Assets do not expire automatically yet; implement scheduled retention cleanup before real customer use.
- PhonePe verified server-side payments and idempotent webhooks; Shiprocket adapter and order lifecycle. Credentials in `.env.example` are placeholders, not working integrations. Cart/checkout are intentionally not enabled while prices, artwork and fulfillment remain unfinalized.
- Production auth/RBAC for studio instead of shared token, audit trail, global abuse limits, retention job, backups and observability.
- End-to-end visual/browser validation, exact dependency lockfiles, full build, dependency audit and deployment.

The local port binds only to localhost. Before exposing the app, configure HTTPS, `SECURE_COOKIES=true`, `APP_ORIGIN`, actual account authentication, production studio authentication, global request throttling and request-body limits at the reverse proxy. Current per-session preview/upload quotas are development safeguards and can be bypassed by starting a fresh session.

## References used

Latest user decision: manual processing in ChatGPT, future OpenAI API. Approved integrations: PhonePe and Shiprocket; separate app using existing AWS infrastructure. Read-only reference inspection: `Karthikraja-P/Vastrax-Complete-Design/package.json`, `Karthikraja-P/VastraX-Webapp/backend/requirements.txt`. No VastraX source or production resources were changed.
