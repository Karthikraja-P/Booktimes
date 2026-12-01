# Booktimes AWS deployment — 1 December 2026

**Backend deployed and live checks passed.**

| Setting | Value |
| --- | --- |
| Region | Mumbai (`ap-south-1`) |
| CloudFormation stack | `booktimes-backend-dev` |
| Stack status | `UPDATE_COMPLETE` |
| API base URL | `https://rndywb4bha.execute-api.ap-south-1.amazonaws.com` |
| Health endpoint | `/api/health` |
| Runtime | Python 3.13, FastAPI + Mangum |
| Storage | Dedicated DynamoDB table and private encrypted S3 bucket |
| Studio token | AWS Secrets Manager; token is not stored in this repository |
| Deployed backend source commit | `27ac94ecf34e90aa3627fd5ad33e013b98ebe4ee` |
| Image processing | Manual in ChatGPT |
| Checkout | Disabled in the current milestone |

Deployment applied the previously prepared change set. All changes were additions for Booktimes. No existing VastraX resources were modified.

## Live verification

Executed `scripts/smoke-aws.py` from AWS CloudShell against the actual deployed API, using a generated solid-color PNG, not a child's photo:

- Health and catalogue: success; six books and six collections returned.
- Authorized upload/read through private S3: success.
- Anonymous asset access denied; a different customer's session could not read the test asset.
- Tamil-book draft persisted in DynamoDB; duplicate preview requests returned the same job.
- Studio task start, synthetic preview upload and exact-result customer approval: success.
- Synthetic customer data removed and session revoked after the check.

The smoke script retrieved the studio secret directly into memory for its API calls. No secret value was logged or saved.

The admin backend update at commit `17a87c27eaae0439db15cf40b7481ba49ea12b36` passed all 37 backend tests in GitHub CI, including the full isolated HTTP/PDF flow; frontend typecheck/build also passed. SAM validation/build and deployment completed with `UPDATE_COMPLETE`. The live smoke checks above were repeated successfully. Authenticated `/api/admin/overview` returned the workspace, anonymous requests returned 401, and both providers reported not configured. No real payment or shipment was initiated.

## Local frontend connection

The frontend belongs on http://localhost:3001. Its ignored `frontend/.env.local` has been configured with the deployed API base URL. `frontend/.env.example` provides the same public setting for fresh checkouts.

The frontend process launched inside the assistant's restricted execution session cannot make outbound HTTPS requests to AWS (`EACCES`). This is an execution-environment limitation; the backend passed its live tests from AWS. Launch the frontend in your regular PowerShell window:

```powershell
& 'C:\Users\ADMIN\Documents\Codex\2026-11-30\new-chat\booktimes\scripts\start-frontend.ps1' -ApiBaseUrl 'https://rndywb4bha.execute-api.ap-south-1.amazonaws.com'
```

Keep the terminal open. The script uses port 3001 and does not stop or replace VastraX on port 3000. The frontend is now running: `/admin` and `/orders` returned 200, and its proxied `/api/health` returned the deployed admin-enabled response. The admin login page was also visually checked in the browser.

## Studio access

Open the stack's Outputs in the AWS console and find `StudioSecretArn`. An authorized operator can view that secret in Secrets Manager, then enter its value at http://localhost:3001/admin or the standalone studio at http://localhost:3001/studio. Do not copy the token into GitHub or application source.

## Scope

This is a development backend. Persistent catalogue/pricing, immutable templates, manual whole-book page production, private PDF generation, revision approvals, corrections/retries, customer email/password accounts, and payment/shipping adapters are implemented. See `ADMIN_WORKSPACE.md` and `CUSTOMER_ACCOUNTS.md` for their workflow and limits. Real artwork, provider credentials and live provider acceptance tests are still required. Email verification/recovery, per-employee roles, background rendering, refund/courier operations, and automated retention cleanup remain launch work.

## Customer account update

Commit `ce38207086997502d829838eeff3773856514532` passed backend and frontend CI (48 backend tests plus frontend typecheck/build) and was deployed through SAM to the same stack. Live API checks passed registration, authenticated profile access, rejection of customer access to administration, sign-out, wrong-password rejection and login through a separate cookie session. Only a synthetic account with a random password and an `example.invalid` email was used; its sessions were signed out. No real customer credentials were used. The synthetic account record remains in the development table.

The local sign-in and sign-up pages were checked for working eye toggles, wider 640-pixel desktop cards and the requested text removals. Customer accounts are enabled; no simulated OTP or login fallback is used.

## Required mobile number and category navigation

Commit `27ac94ecf34e90aa3627fd5ad33e013b98ebe4ee` passed all 49 backend tests and frontend CI checks, then deployed through SAM. Live checks verified missing/invalid mobile rejection, valid registration, private normalized mobile persistence in DynamoDB, and logout. A synthetic account and reserved example telephone number were used, with no SMS sent. The synthetic account remains in the development table.

The homepage category list was checked in the browser: Learning displayed only My ABC Adventure, Adventure stories displayed only The Little Explorer, and selecting a category scrolled the filtered book section into view. The signup telephone input was confirmed mandatory.
