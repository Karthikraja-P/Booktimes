import tempfile
import time
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from app.repositories.records import SQLiteRepository
from app.services import accounts as auth
from app.services.personalization import record, RuleError


class Accounts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = SQLiteRepository(Path(self.temp.name) / "records.db")
        self.password = "A long test passphrase!"

    def register(self, *args, **kwargs):
        return auth.register(*args, **kwargs, mobile="9876543210")

    def tearDown(self):
        self.temp.cleanup()

    def test_signup_keeps_guest_stories_and_rotates_sessions(self):
        guest = self.repo.save(record("session", "guest", expires_at=time.time()+500))
        self.repo.save(record("draft", "guest", name="Synthetic"))
        account, token = self.register(self.repo, "Test Parent", "Parent@Example.test ", self.password, guest)
        self.assertEqual(account["email"], "parent@example.test")
        self.assertEqual(account["owner"], "guest")
        self.assertIsNone(self.repo.get(guest["id"]))
        self.assertEqual(len(self.repo.list("draft", account["owner"])), 1)
        self.assertEqual(auth.session(self.repo, token)["account_id"], account["id"])
        self.assertNotIn("password_hash", auth.public_account(account))
        self.assertNotEqual(account["password_hash"], self.password)

    def test_login_restores_owner_in_another_browser_and_revokes_old_session(self):
        account, token = self.register(self.repo, "Parent", "parent@example.test", self.password)
        previous = auth.session(self.repo, token)
        logged_in, fresh = auth.login(self.repo, "PARENT@example.test", self.password, previous)
        self.assertEqual(logged_in["owner"], account["owner"])
        self.assertNotEqual(token, fresh)
        self.assertIsNone(auth.session(self.repo, token))
        self.assertEqual(auth.current_account(self.repo, auth.session(self.repo, fresh))["id"], account["id"])

    def test_wrong_password_and_unknown_email_have_same_error(self):
        self.register(self.repo, "Parent", "parent@example.test", self.password)
        for email in ("parent@example.test", "unknown@example.test"):
            with self.assertRaises(RuleError) as result:
                auth.login(self.repo, email, "incorrect password")
            self.assertEqual(result.exception.code, "INVALID_CREDENTIALS")

    def test_mobile_is_required_and_normalized(self):
        with self.assertRaises(RuleError):
            auth.register(self.repo,"Parent","missing@example.test",self.password)
        with self.assertRaises(RuleError):
            auth.register(self.repo,"Parent","invalid@example.test",self.password,mobile="123")
        account,_=auth.register(self.repo,"Parent","valid@example.test",self.password,mobile="98765 43210")
        self.assertEqual(account["mobile"],"+919876543210")

    def test_short_password_is_rejected(self):
        with self.assertRaises(RuleError):
            self.register(self.repo, "Parent", "parent@example.test", "short")
        self.assertEqual(self.repo.list("account"), [])

    def test_password_salts_are_unique(self):
        first = auth.hash_password(self.password)
        second = auth.hash_password(self.password)
        self.assertNotEqual(first, second)
        self.assertTrue(auth.verify_password(self.password, first))
        self.assertFalse(auth.verify_password("wrong", first))

    def test_duplicate_case_insensitive_email_cannot_overwrite_password(self):
        account, _ = self.register(self.repo, "Parent", "parent@example.test", self.password)
        with self.assertRaises(RuleError):
            self.register(self.repo, "Other", "PARENT@example.test", "Another long password")
        self.assertEqual(self.repo.get(account["id"])["password_hash"], account["password_hash"])

    def test_expired_or_revoked_session_cannot_restore_account(self):
        _, token = self.register(self.repo, "Parent", "parent@example.test", self.password)
        session = auth.session(self.repo, token)
        self.repo.save({**session, "expires_at": time.time()-1}, session["version"])
        self.assertIsNone(auth.session(self.repo, token))

    def test_accounts_have_separate_owners(self):
        first, _ = self.register(self.repo, "One", "one@example.test", self.password)
        second, _ = self.register(self.repo, "Two", "two@example.test", self.password)
        self.assertNotEqual(first["owner"], second["owner"])

    def test_repeated_attempts_are_rate_limited(self):
        for _ in range(10):
            auth.throttle(self.repo, "email:test")
        with self.assertRaises(RuleError) as result:
            auth.throttle(self.repo, "email:test")
        self.assertEqual(result.exception.status, 429)

    def test_concurrent_registration_does_not_share_guest_owner(self):
        guest = self.repo.save(record("session", "guest", expires_at=time.time()+500))
        def create(index):
            return self.register(self.repo, "Parent", f"parent{index}@example.test", self.password, guest)[0]
        with ThreadPoolExecutor(max_workers=2) as executor:
            accounts = list(executor.map(create, (1, 2)))
        self.assertNotEqual(accounts[0]["owner"], accounts[1]["owner"])


if __name__ == "__main__":
    unittest.main()
