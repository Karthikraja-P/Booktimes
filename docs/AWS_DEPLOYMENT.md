# Booktimes AWS deployment — 1 December 2026

**Backend deployed and live checks passed.**

| Setting | Value |
| --- | --- |
| Region | Mumbai (`ap-south-1`) |
| CloudFormation stack | `booktimes-backend-dev` |
| Stack status | `CREATE_COMPLETE` |
| API base URL | `https://rndywb4bha.execute-api.ap-south-1.amazonaws.com` |
| Health endpoint | `/api/health` |
| Runtime | Python 3.13, FastAPI + Mangum |
| Storage | Dedicated DynamoDB table and private encrypted S3 bucket |
| Studio token | AWS Secrets Manager; token is not stored in this repository |
| Deployed backend source commit | `02c99330926ced33326110417e7230866428ca6c` |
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

The smoke script retrieved the studio secret directly into memory for its API calls. No secret value was logged or saved. The earlier GitHub checks passed all 19 backend tests and the frontend typecheck/build; the Lambda packaging workflow also passed.

## Local frontend connection

The frontend belongs on http://localhost:3001. Its ignored `frontend/.env.local` has been configured with the deployed API base URL. `frontend/.env.example` provides the same public setting for fresh checkouts.

The frontend process launched inside the assistant's restricted execution session cannot make outbound HTTPS requests to AWS (`EACCES`). This is an execution-environment limitation; the backend passed its live tests from AWS. Launch the frontend in your regular PowerShell window:

```powershell
& 'C:\Users\ADMIN\Documents\Codex\2026-11-30\new-chat\booktimes\scripts\start-frontend.ps1' -ApiBaseUrl 'https://rndywb4bha.execute-api.ap-south-1.amazonaws.com'
```

Keep the terminal open. The script uses port 3001 and does not stop or replace VastraX on port 3000. The assistant-started Booktimes process was stopped to free port 3001. Local browser-to-backend verification remains pending until the frontend is started outside that restricted session.

## Studio access

Open the stack's Outputs in the AWS console and find `StudioSecretArn`. An authorized operator can view that secret in Secrets Manager, then enter its value in the studio at http://localhost:3001/studio. Do not copy the token into GitHub or application source.

## Scope

This is the development backend milestone. Whole-book production, PDF generation, payment/shipping integrations, customer accounts, production studio RBAC, and automated retention cleanup remain unfinished. Existing launch requirements in the implementation status still apply.
