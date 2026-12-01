# Booktimes admin workspace

Open http://localhost:3001/admin and use the existing studio token. The token stays in browser memory and is checked by the API. This is a shared operator credential, not individual staff accounts or role-based access.

## Available workflows

- Catalogue: create/edit/archive books, cover artwork, supported book languages/styles, format prices and shipping charges. Amounts are stored in integer paise. Blank format prices disable ordering; zero explicitly permits a free order. Concurrent stale edits are rejected.
- Templates: upload ordered page artwork and optional character masks, set trim/bleed dimensions, save immutable revisions, and activate one for new orders. Existing orders retain their original template and price snapshot.
- Studio: prepare character references manually in ChatGPT, upload results, and handle failed tasks or requested corrections. No automatic image generation is introduced.
- Orders: upload every personalized page, compose a private PDF and watermarked customer preview, obtain separate customer and operator approval of the exact current revision, and track printing stages. Changing a page or requesting a correction clears approvals and PDFs.
- Release: final customer download requires both approvals and a verified production payment (or an explicitly free order). Physical production additionally requires at least 300 DPI. Sandbox payments cannot unlock fulfillment.
- Activity: operator actions are recorded against the shared studio identity.

## Customer review

Open http://localhost:3001/orders in the same browser that created the character draft. An approved character, published template and configured format price are required. Customers can review a watermarked book, request changes, approve its revision, and access the final PDF after release gates pass.

## External services

PhonePe and Shiprocket adapters fail closed when configuration is absent. Configure backend environment variables from `.env.example`; keep credentials outside Git. PhonePe status is fetched server-side and checked against the frozen order amount. Webhook authorization must also be configured. Shiprocket creates a prepaid shipment only for a paid/free, approved, printed physical order; tracking is refreshed from the provider. Courier assignment, labels, pickup scheduling, refunds and reconciliation remain operational follow-up work. No live provider transaction has been tested without credentials.

## Artwork and deployment limits

Templates and personalized pages must be supplied by the studio. Tamil text must already be rendered into the artwork; the website interface remains English. PDFs use supplied raster artwork, template trim/bleed boxes, and resolution checks. The synchronous Lambda renderer accepts up to 80 pages and 20 MB combined artwork with an 18-second processing budget; larger books need background rendering. Uploads accept JPEG/PNG up to 4 MB each and normalize to at most 4096 pixels.

Customer email/password accounts are available with revocable seven-day sessions; signing in restores account stories across browsers. See `CUSTOMER_ACCOUNTS.md`. Email verification/recovery, per-employee roles, retention tooling, background rendering and production printing proof checks remain launch work. Paid or shipped orders cannot be removed using customer self-service deletion.

## Verification

Run backend tests with `python -m unittest discover -s tests -v` from `backend`, after installing `requirements-dev.txt`. Tests cover catalogue/template persistence, pricing snapshots, ownership, approvals, correction invalidation, payment amount verification, sandbox separation, shipping gates, and a complete isolated HTTP/PDF flow. Run `npm run typecheck` and `npm run build` from `frontend`.
