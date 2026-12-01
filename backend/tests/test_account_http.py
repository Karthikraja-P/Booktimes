import importlib.util
import os
import tempfile
import unittest
from unittest.mock import patch

AVAILABLE = all(importlib.util.find_spec(x) for x in ("fastapi", "PIL", "httpx"))


@unittest.skipUnless(AVAILABLE, "Install API development requirements for account integration checks")
class AccountHttp(unittest.TestCase):
    def test_signup_login_logout_and_cross_browser_private_stories(self):
        from fastapi.testclient import TestClient
        from app.main import app
        from app.services.personalization import record
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"SQLITE_PATH":temp+"/db", "ASSET_ROOT":temp+"/assets", "APP_ORIGIN":"http://localhost:3001"}):
            with TestClient(app) as browser:
                origin={"Origin":"http://localhost:3001"}
                details={"name":"Synthetic Parent", "mobile":"9876543210", "email":"parent@example.test", "password":"A long test password!"}
                self.assertEqual(browser.post("/api/auth/register",json=details).status_code,403)
                self.assertEqual(browser.post("/api/auth/register",headers=origin,json={k:v for k,v in details.items() if k!="mobile"}).status_code,422)
                browser.post("/api/session",headers=origin)
                old=browser.cookies.get("bt_session")
                from app.services.accounts import session
                guest=session(app.state.repo,old)
                app.state.repo.save(record("draft",guest["owner"],name="Synthetic"))
                result=browser.post("/api/auth/register",headers=origin,json=details)
                self.assertEqual(result.status_code,201,result.text)
                self.assertIn("HttpOnly",result.headers["set-cookie"])
                self.assertIn("SameSite=strict",result.headers["set-cookie"])
                self.assertIsNone(session(app.state.repo,old))
                self.assertNotIn("password",result.text)
                self.assertEqual(browser.get("/api/auth/me").json()["user"]["email"],details["email"])
                self.assertEqual(len(browser.get("/api/personalizations").json()),1)
                signed_cookie=browser.cookies.get("bt_session")
                self.assertEqual(browser.post("/api/auth/logout",headers=origin).status_code,200)
                self.assertIsNone(session(app.state.repo,signed_cookie))
                self.assertIsNone(browser.get("/api/auth/me").json()["user"])
                self.assertEqual(browser.get("/api/personalizations").status_code,401)
                wrong=browser.post("/api/auth/login",headers=origin,json={"email":details["email"],"password":"Wrong password!"})
                self.assertEqual(wrong.status_code,401)
                browser.cookies.clear()
                valid=browser.post("/api/auth/login",headers=origin,json={"email":details["email"].upper(),"password":details["password"]})
                self.assertEqual(valid.status_code,200,valid.text)
                self.assertEqual(len(browser.get("/api/personalizations").json()),1)
                browser.post("/api/auth/logout",headers=origin)
                other=browser.post("/api/auth/register",headers=origin,json={**details,"email":"other@example.test"})
                self.assertEqual(other.status_code,201,other.text)
                self.assertEqual(browser.get("/api/personalizations").json(),[])
                self.assertEqual(browser.get("/api/admin/overview").status_code,401)
