"""Verify a deployed development API using disposable synthetic data only.

No real child photograph is used. The optional studio token is retrieved into
process memory through the AWS CLI and is never printed or written to disk.
"""
import argparse
import http.cookiejar
import json
import struct
import subprocess
import time
import urllib.error
import urllib.request
import uuid
import zlib


def synthetic_png():
    def chunk(kind, data):
        return struct.pack("!I", len(data)) + kind + data + struct.pack("!I", zlib.crc32(kind + data))
    pixels = b"".join(b"\x00" + b"\xd5\xb2\x93" * 300 for _ in range(300))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack("!2I5B", 300, 300, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b"")


def run(args):
    base = args.api_url.rstrip("/")
    owner = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    stranger = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    anonymous = urllib.request.build_opener()

    def request(path, method="GET", payload=None, image=None, token=None, expected=200, client=owner):
        headers = {"Origin": args.origin}
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode()
        if image is not None:
            boundary = "booktimes" + uuid.uuid4().hex
            headers["Content-Type"] = "multipart/form-data; boundary=" + boundary
            data = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="synthetic-test.png"\r\nContent-Type: image/png\r\n\r\n'.encode() + image + f'\r\n--{boundary}--\r\n'.encode())
        if token:
            headers["Authorization"] = "Bearer " + token
        for attempt in range(4):
            try:
                with client.open(urllib.request.Request(base + path, data=data, headers=headers, method=method), timeout=30) as response:
                    assert response.status == expected, f"Unexpected status for {method} {path}"
                    raw = response.read()
                    return json.loads(raw) if "application/json" in response.headers.get("Content-Type", "") else raw
            except urllib.error.HTTPError as error:
                if error.code == 429 and attempt < 3:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                if error.code == expected:
                    return None
                raise RuntimeError(f"{method} {path}: HTTP {error.code}") from None

    health = request("/api/health", client=anonymous)
    assert health["status"] == "ok"
    catalogue = request("/api/catalog", client=anonymous)
    assert len(catalogue["books"]) == 6 and len(catalogue["collections"]) == 6
    print("PASS health and catalogue")

    created = False
    stranger_created = False
    try:
        request("/api/session", "POST")
        created = True
        image = synthetic_png()
        asset = request("/api/assets", "POST", image=image)
        assert request("/api/assets/" + asset["id"]).startswith(b"\x89PNG")
        request("/api/assets/" + asset["id"], client=anonymous, expected=401)
        request("/api/session", "POST", client=stranger)
        stranger_created = True
        request("/api/assets/" + asset["id"], client=stranger, expected=404)
        print("PASS private S3 upload, retrieval and cross-session isolation")

        draft = request("/api/personalizations", "POST", payload={"book_id": "abc-adventure", "name": "Synthetic Test", "language": "ta", "style": "semi-realistic", "pronouns": "they", "photo_id": asset["id"], "consent": True})
        assert draft["language"] == "ta"
        job = request("/api/generation/preview", "POST", payload={"draft_id": draft["id"]}, expected=202)
        repeated = request("/api/generation/preview", "POST", payload={"draft_id": draft["id"]}, expected=202)
        assert repeated["id"] == job["id"] and job["state"] == "queued"
        request("/api/studio/jobs", client=anonymous, expected=401)
        print("PASS Tamil-book draft, durable preview request and duplicate protection")

        if args.studio_secret_arn:
            token = subprocess.check_output(["aws", "secretsmanager", "get-secret-value", "--secret-id", args.studio_secret_arn, "--region", args.region, "--query", "SecretString", "--output", "text"]).decode().strip()
            request(f'/api/studio/jobs/{job["id"]}/start', "POST", token=token)
            result = request(f'/api/studio/jobs/{job["id"]}/result', "POST", token=token, image=image)
            approved = request(f'/api/personalizations/{draft["id"]}/approve', "POST", payload={"asset_id": result["output_id"]})
            assert approved["state"] == "identity_approved"
            print("PASS studio upload and exact-result customer approval")
        else:
            print("SKIP studio flow: secret identifier not supplied")
    finally:
        if created:
            request("/api/my-data", "DELETE")
            request("/api/personalizations", expected=401)
            print("PASS synthetic data cleanup and session revocation")
        if stranger_created:
            request("/api/my-data", "DELETE", client=stranger)
    print("LIVE CHECKS PASSED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", required=True)
    parser.add_argument("--origin", default="http://localhost:3001")
    parser.add_argument("--region", default="ap-south-1")
    parser.add_argument("--studio-secret-arn")
    run(parser.parse_args())
