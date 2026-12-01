import importlib.util
import os
import tempfile
import unittest
from io import BytesIO
from unittest.mock import patch

AVAILABLE = all(importlib.util.find_spec(x) for x in ("fastapi", "PIL", "httpx", "reportlab"))


@unittest.skipUnless(AVAILABLE, "Install API development requirements for admin/PDF integration checks")
class AdminHttpFlow(unittest.TestCase):
    def test_catalogue_template_order_pdf_approval_and_revision_invalidation(self):
        from fastapi.testclient import TestClient
        from PIL import Image
        from app.main import app
        from app.core.secrets import get_admin_token
        get_admin_token.cache_clear()
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"SQLITE_PATH": temp + "/db.sqlite3", "ASSET_ROOT": temp + "/assets", "ADMIN_TOKEN": "a"*40, "APP_ORIGIN": "http://localhost:3001", "ADMIN_SECRET_ARN": ""}):
            with TestClient(app) as client:
                origin = {"Origin": "http://localhost:3001"}
                admin = {**origin, "Authorization": "Bearer " + "a"*40}
                def post(path, **kwargs):
                    result = client.post(path, headers=admin, **kwargs)
                    self.assertEqual(result.status_code, 200, result.text)
                    return result.json()
                def customer(path, **kwargs):
                    result = client.post(path, headers=origin, **kwargs)
                    self.assertIn(result.status_code, (200, 202), result.text)
                    return result.json()
                self.assertEqual(client.get("/api/admin/overview").status_code, 401)
                book = client.get("/api/catalog").json()["books"][0]
                fields = ("id", "version", "title", "ta", "description", "collection", "age", "color", "symbol", "languages", "styles", "active", "available", "prices", "shipping_minor")
                payload = {k: book[k] for k in fields}
                payload["prices"] = {"pdf": 0}
                saved = client.put("/api/admin/books", headers=admin, json=payload)
                self.assertEqual(saved.status_code, 200, saved.text)
                data = BytesIO()
                Image.new("RGB", (600, 600), "#d5b293").save(data, format="PNG")
                raw = data.getvalue()
                asset = post("/api/admin/assets", files={"file": ("template.png", raw, "image/png")})
                template = post("/api/admin/templates", json={"book_id": book["id"], "label": "Test revision", "trim_width_mm": 50, "trim_height_mm": 50, "bleed_mm": 0, "pages": [{"number": 1, "asset_id": asset["id"], "masks": {}}]})
                post(f'/api/admin/templates/{template["id"]}/activate')
                customer("/api/session")
                photo = customer("/api/assets", files={"file": ("photo.png", raw, "image/png")})
                draft = customer("/api/personalizations", json={"book_id": book["id"], "name": "Synthetic", "language": "ta", "style": "semi-realistic", "pronouns": "they", "photo_id": photo["id"], "consent": True})
                job = customer("/api/generation/preview", json={"draft_id": draft["id"]})
                post(f'/api/studio/jobs/{job["id"]}/start')
                result = post(f'/api/studio/jobs/{job["id"]}/result', files={"file": ("identity.png", raw, "image/png")})
                customer(f'/api/personalizations/{draft["id"]}/approve', json={"asset_id": result["output_id"]})
                order_payload = {"draft_id": draft["id"], "format": "pdf", "buyer": {"name": "Synthetic Buyer", "email": "test@example.test"}}
                tampered = client.post("/api/orders", headers=origin, json={**order_payload, "total_minor": 1})
                self.assertEqual(tampered.status_code, 422)
                order = customer("/api/orders", json=order_payload)
                self.assertEqual(order["total_minor"], 0)
                self.assertNotIn("final_pdf_id", order)
                post(f'/api/admin/orders/{order["id"]}/pages/1', files={"file": ("page.png", raw, "image/png")})
                rendered = post(f'/api/admin/orders/{order["id"]}/render')
                self.assertEqual(client.get(f'/api/orders/{order["id"]}/pdf?final=true').status_code, 409)
                self.assertEqual(client.get(f'/api/assets/{rendered["final_pdf_id"]}').status_code, 409)
                preview = client.get(f'/api/orders/{order["id"]}/pdf').json()
                self.assertTrue(client.get(preview["url"]).content.startswith(b"%PDF"))
                customer(f'/api/orders/{order["id"]}/approve', json={"revision": rendered["revision"]})
                post(f'/api/admin/orders/{order["id"]}/approve', json={"revision": rendered["revision"]})
                final = client.get(f'/api/orders/{order["id"]}/pdf?final=true').json()
                self.assertTrue(client.get(final["url"]).content.startswith(b"%PDF"))
                post(f'/api/admin/orders/{order["id"]}/pages/1', files={"file": ("changed.png", raw, "image/png")})
                old = client.post(f'/api/orders/{order["id"]}/approve', headers=origin, json={"revision": rendered["revision"]})
                self.assertEqual(old.status_code, 409)
                self.assertEqual(client.get(f'/api/assets/{rendered["final_pdf_id"]}').status_code, 409)
                self.assertTrue(client.get("/api/admin/overview", headers=admin).json()["audit"])
                self.assertEqual(client.delete("/api/my-data", headers=origin).status_code, 200)
        get_admin_token.cache_clear()


if __name__ == "__main__":
    unittest.main()
