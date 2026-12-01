# Booktimes contributor instructions

- Canonical repository: https://github.com/Karthikraja-P/Booktimes.
- Local Booktimes frontend uses http://localhost:3001 and its native backend uses http://127.0.0.1:8001. Port 3000 belongs to VastraX; do not stop or replace its server. Docker keeps API port 8000 internal and maps frontend host port 3001 to container port 3000.
- User preference: after completing authorized Booktimes code changes, run relevant checks, commit and push them to this repository. Report the commit and any checks that could not run. Do not claim a push succeeded without verifying the remote branch.
- Preserve existing remote history and unrelated changes. Never force-push by default.
- Keep pages/routes thin; put frontend behavior under `frontend/src/features` and backend business rules under `backend/app/services`.
- Keep image processing manual in ChatGPT. Do not introduce automatic image API calls without a new user instruction.
- Keep the website interface in English. English/Tamil selection applies only to book content and must never change navigation, form labels or the document language.
- Never commit secrets, environment files, customer photographs, generated personal books, databases, virtual environments, node_modules, build output or caches.
- Current production gaps are documented in `docs/IMPLEMENTATION_STATUS.md`; keep status honest.
