# Customer accounts

Email/password registration and sign-in are connected at `/sign-up` and `/sign-in`. `/account` shows the signed-in profile, My stories, My book orders and Sign out. This follows VastraX's email/password customer flow, with Booktimes-specific account records and sessions.

New registrations require a mobile number. A 10-digit Indian mobile number is normalized with +91; international numbers require a +country code (8-15 digits overall). The backend rejects missing or invalid values and stores the normalized number privately on the account. Existing accounts can continue signing in without re-registering. This is format validation, not SMS/OTP verification.

Accounts use the existing dedicated Booktimes DynamoDB table in AWS (SQLite locally). Passwords are salted PBKDF2-HMAC-SHA256 hashes with 600,000 iterations. No password or authentication token is returned in account JSON or stored in browser localStorage. A random revocable seven-day session is stored as a hash server-side and sent using an HttpOnly, SameSite=Strict cookie. Production HTTPS frontends must set `SECURE_COOKIES=true`; localhost development uses false.

Creating an account attaches the current guest owner's stories, orders and private artwork to that account and rotates guest sessions. A guest owner can attach to only one account. Signing in on another browser restores the account owner and its saved data. Signing in to an existing account does not import another guest's stories. Sign-out revokes the current server-side session, then clears its cookie. Signing in again restores saved data after a session expires.

Email addresses are normalized; unique deterministic account IDs prevent duplicate concurrent registrations. Authentication attempts are limited persistently by normalized email and trusted API Gateway source IP. Customer sessions never grant studio/admin access. The existing origin checks protect state-changing requests.

The existing photo/draft deletion action revokes sessions and deletes personal book data; it does not delete account credentials. Paid/shipped order retention rules still apply. Email ownership verification, email password recovery, social sign-in and MFA are not implemented. There is no simulated OTP or demo login fallback. Do not describe email addresses as verified.

Tests cover salted hashes, guest data preservation, duplicate emails, concurrent guest signup, invalid credentials, rate limits, expiry, session rotation, logout, private data across browsers, and denial of customer access to administration. Run all backend tests and the frontend build before deploying.
