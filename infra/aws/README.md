# Booktimes AWS backend

This follows the VastraX serverless architecture: **API Gateway HTTP API → Python FastAPI on Lambda → DynamoDB records + private S3 assets**. The Lambda entrypoint is `app.lambda_entry.handler`, using Mangum. Personalization stays manual in ChatGPT.

## Deploy

Install Python 3.13, AWS CLI and AWS SAM CLI. Authenticate to the intended AWS account using your existing profile or SSO session. From the repository root:

```powershell
.\scripts\deploy-aws.ps1
```

Default region is `ap-south-1`; the development stack is `booktimes-backend-dev`, and frontend origin is `http://localhost:3001`. The script packages dependencies for Lambda, deploys the stack, prints the endpoint and checks `/api/health`. Use the same region as your existing VastraX AWS resources when reusing storage.

To reuse an existing **Booktimes-compatible** DynamoDB table and private S3 bucket:

```powershell
.\scripts\deploy-aws.ps1 -Region ap-south-1 -ExistingTableName YOUR_BOOKTIMES_TABLE -ExistingBucketName YOUR_PRIVATE_BUCKET
```

The table must have string partition key `id` and no sort key. The repository prefixes record keys with `BOOKTIMES#`. The function's S3 permissions cover only `booktimes/*`. A blank resource parameter creates a separate resource in the same AWS account. This does not modify VastraX's Lambda, API routes, tables, bucket policies or IAM roles.

Existing buckets must already block public access and use encryption. Only automatically created buckets get their public-access block and TLS-only policy configured by this stack. Do not use VastraX's public catalogue/results paths for child photos or personalized outputs.

## Connect the frontend

Create the ignored file `frontend/.env.local` containing the actual `ApiBaseUrl` from stack outputs:

```dotenv
INTERNAL_API_URL=https://YOUR_API_ID.execute-api.ap-south-1.amazonaws.com
```

Use the base URL without `/api` or a trailing slash. Restart Next.js with `scripts/start-frontend.ps1`. The website remains at http://localhost:3001; `/api/*` requests are proxied to Lambda, and session cookies remain scoped to the website. CORS wildcard access is not enabled or needed.

## Studio access

The stack generates a random studio token in AWS Secrets Manager. `StudioSecretArn` is the identifier, not the token. An authorized operator can reveal that secret in the AWS console and enter it on `/studio`. Never paste its value into source, GitHub issues, logs or stack outputs. Lambda reads it using its own execution role and caches it for warm invocations.

## Verification

1. `GET API_BASE/api/health` returns `status=ok`, `generation=manual`.
2. `GET http://localhost:3001/api/catalog` returns six collections.
3. Create a browser session and a synthetic-photo draft on localhost, then confirm the prefixed records in the selected DynamoDB table and private PNG in the `booktimes/` prefix.
4. Run the manual studio flow and exact-result customer approval.
5. Verify a different browser/session cannot access the photo or draft.

Images are limited to **4 MB** so multipart requests and base64-encoded Lambda responses fit the synchronous payload allowance. Normalized PNGs are reduced to that limit. Studio uploads use the same limit.

## Development scope and operations

- Runtime: Python 3.13, x86_64, 1024 MB, 30-second timeout. API stage throttling: 5 requests/second and a burst of 10.
- New DynamoDB tables use on-demand billing, encryption and point-in-time recovery. New S3 buckets are private and encrypted. Storage resources are retained on stack deletion to prevent accidental data loss.
- The execution role can read/write only its selected table, `booktimes/` object prefix and studio secret, plus its Lambda logs. IAM changes are part of deployment.
- The API endpoint is reachable on the internet. Protected app endpoints enforce browser session ownership; studio endpoints enforce the operator token. The origin check is a browser CSRF safeguard, not an API authentication scheme.
- This is a development deployment. Full customer accounts, production studio RBAC, preview abuse protection and scheduled child-photo retention cleanup remain launch requirements. Photo deletion removes current app objects; existing buckets with versioning require a separate approved version-deletion policy.
- AWS usage, Secrets Manager, DynamoDB backups and stored assets may incur charges. No GPU or image-generation service is provisioned.
- For an HTTPS production frontend, deploy with `-AppOrigin https://YOUR_FRONTEND_HOST`; the deploy script sets secure cookies automatically.

Deployment is not complete until an authenticated AWS deployment succeeds and the real endpoint is verified. Configuration files alone do not mean the backend is live.
