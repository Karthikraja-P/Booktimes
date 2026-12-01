"""Run with installed API requirements plus httpx: python -m unittest discover -s tests."""
import importlib.util
import os
import tempfile
import unittest
from io import BytesIO
from unittest.mock import patch

HAS_HTTP = all(importlib.util.find_spec(x)
               for x in ("fastapi", "PIL", "httpx"))


@unittest.skipUnless(HAS_HTTP, "Install API requirements and httpx for HTTP integration checks")
class HttpFlow(unittest.TestCase):
    def test_customer_to_studio_to_approval_and_deletion(self):
        from fastapi.testclient import TestClient
        from PIL import Image
        from app.main import app
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"SQLITE_PATH": f"{temp}/db.sqlite3", "ASSET_ROOT": f"{temp}/assets", "ADMIN_TOKEN": "a"*40, "APP_ORIGIN": "http://localhost:3000"}):
            with TestClient(app) as client:
                origin = {"Origin": "http://localhost:3000"}
                studio = {**origin, "Authorization": "Bearer "+"a"*40}
                self.assertEqual(client.post("/api/session").status_code, 403)
                self.assertEqual(client.post(
                    "/api/session", headers=origin).status_code, 200)
                image = BytesIO()
                Image.new("RGB", (300, 300), "#d5b293").save(
                    image, format="PNG")
                uploaded = client.post(
                    "/api/assets", headers=origin, files={"file": ("photo.png", image.getvalue(), "image/png")})
                self.assertEqual(uploaded.status_code, 200, uploaded.text)
                photo = uploaded.json()["id"]
                data = {"book_id": "abc-adventure", "name": "Aarav", "language": "en",
                        "style": "semi-realistic", "pronouns": "he", "photo_id": photo, "consent": True}
                draft = client.post("/api/personalizations",
                                    headers=origin, json=data).json()
                job = client.post(
                    "/api/generation/preview", headers=origin, json={"draft_id": draft["id"]}).json()
                self.assertEqual(job["state"], "queued")
                self.assertEqual(client.get(
                    "/api/studio/jobs").status_code, 401)
                self.assertEqual(client.post(
                    f'/api/studio/jobs/{job["id"]}/start', headers=studio).status_code, 200)
                result = client.post(f'/api/studio/jobs/{job["id"]}/result', headers=studio, files={
                                     "file": ("result.png", image.getvalue(), "image/png")}).json()
                self.assertEqual(result["state"], "completed")
                self.assertEqual(client.get(
                    f'/api/assets/{result["output_id"]}').status_code, 200)
                approved = client.post(
                    f'/api/personalizations/{draft["id"]}/approve', headers=origin, json={"asset_id": result["output_id"]})
                self.assertEqual(approved.json()["state"], "identity_approved")
                self.assertEqual(client.delete(
                    "/api/my-data", headers=origin).status_code, 200)
                self.assertEqual(client.get(
                    f"/api/assets/{photo}").status_code, 401)


if __name__ == "__main__":
    unittest.main()
