# Where to edit Booktimes

Open the repository root in Visual Studio Code. This gives you both apps, scripts and documentation in one workspace.

| Change | File or directory |
| --- | --- |
| Header, footer and switching customer views | `frontend/src/app/page.tsx` |
| Storefront, hero, collections and book cards | `frontend/src/features/catalog/Storefront.tsx` |
| Personalization form and preview | `frontend/src/features/personalization/PersonalizationWizard.tsx` |
| Customer saved stories | `frontend/src/features/personalization/MyStories.tsx` |
| Customer state, API actions and polling | `frontend/src/features/personalization/useBooktimes.ts` |
| Manual studio workspace | `frontend/src/features/studio/StudioWorkspace.tsx` |
| Shared book cover | `frontend/src/components/BookCover.tsx` |
| Shared frontend API client | `frontend/src/lib/api.ts` |
| Frontend data types | `frontend/src/types/index.ts` |
| Colors, layout, mobile styles and fonts | `frontend/src/styles/globals.css` |
| Page metadata and global CSS entry | `frontend/src/app/layout.tsx` |
| Backend assembly | `backend/app/main.py` |
| HTTP endpoints grouped by feature | `backend/app/api/routes/` |
| Session/studio authorization | `backend/app/core/security.py` |
| HTTP safeguards and error responses | `backend/app/core/http.py` |
| API input schemas | `backend/app/models/requests.py` |
| Catalogue data | `backend/app/services/catalog.py` |
| Personalization and approval rules | `backend/app/services/personalization.py` |
| Image validation/normalization | `backend/app/services/images.py` |
| Manual ChatGPT instructions | `backend/app/services/studio.py` |
| SQLite / DynamoDB access | `backend/app/repositories/records.py` |
| Local / private S3 assets | `backend/app/storage/assets.py` |
| Backend tests | `backend/tests/` |
| Environment variable names | `.env.example` |
| Local containers | `compose.yaml` |
| Start commands | `scripts/` |

## Boundaries

Frontend pages compose feature views. The shared hook owns customer flow state. UI calls the API client; it never reads databases or private object storage directly.

The website interface stays in English. `bookLanguage` in the personalization hook controls only the book content language sent as `language` to the backend. Selecting Tamil must not translate the website or change its HTML `lang="en"` attribute.

Backend routes translate HTTP requests into service calls. Services own business rules. Repositories store records; storage adapters store private bytes. `main.py` assembles these pieces without carrying endpoint implementations.

## Working on this repository

Commit small, related changes with a clear message. Run backend tests after service/storage/auth changes. Run frontend typecheck and build after UI changes. Push completed changes to the canonical repository, following the user's standing preference in `AGENTS.md`.

`frontend/` and `backend/` replace the original `web/` and `api/` names. If an older terminal is still running from `web/`, stop that process and restart using the scripts below. Generated dependency/cache folders are local only and must never be committed.
