import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from app.services.personalization import RuleError, approve_identity, claim_job, create_draft, owned, record, request_identity
from app.repositories.records import Conflict, SQLiteRepository
from app.storage.assets import LocalStorage
from app.services.studio import build_prompt


class BusinessRules(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = SQLiteRepository(Path(self.temp.name) / "db.sqlite3")
        self.photo = self.repo.save(
            record("asset", "alice", key="private.png", purpose="reference"))
        self.payload = {"book_id": "abc-adventure", "name": "  ஆதவ்  ", "language": "ta",
                        "style": "semi-realistic", "pronouns": "he", "photo_id": self.photo["id"], "consent": True}

    def tearDown(self):
        self.temp.cleanup()

    def draft(self):
        return create_draft(self.repo, "alice", self.payload)

    def test_tamil_name_and_consent_recorded(self):
        draft = self.draft()
        self.assertEqual(draft["name"], "ஆதவ்")
        self.assertGreater(draft["consent_at"], 0)

    def test_consent_cannot_be_missing(self):
        self.payload["consent"] = False
        with self.assertRaises(RuleError) as error:
            self.draft()
        self.assertEqual(error.exception.code, "CONSENT_REQUIRED")

    def test_cross_customer_photo_rejected(self):
        self.photo["owner"] = "bob"
        self.repo.save(self.photo, self.photo["version"])
        with self.assertRaises(RuleError) as error:
            self.draft()
        self.assertEqual(error.exception.status, 404)

    def test_unavailable_book_cannot_be_requested(self):
        self.payload["book_id"] = "moonlight"
        with self.assertRaises(RuleError):
            self.draft()

    def test_invalid_fields_are_rejected(self):
        for key, value in [("name", "<script>"), ("name", " "), ("language", "de"), ("style", "arbitrary"), ("pronouns", "unknown")]:
            with self.subTest(key=key, value=value):
                payload = {**self.payload, key: value}
                with self.assertRaises(RuleError):
                    create_draft(self.repo, "alice", payload)

    def test_double_clicks_and_concurrent_requests_create_one_job(self):
        draft = self.draft()
        with ThreadPoolExecutor(max_workers=8) as pool:
            jobs = list(pool.map(lambda _: request_identity(
                self.repo, "alice", draft["id"]), range(16)))
        self.assertEqual(len({j["id"] for j in jobs}), 1)
        self.assertEqual(len(self.repo.list("job")), 1)

    def test_job_survives_repository_restart(self):
        draft = self.draft()
        job = request_identity(self.repo, "alice", draft["id"])
        restarted = SQLiteRepository(self.repo.path)
        self.assertEqual(restarted.get(job["id"])["state"], "queued")

    def test_approval_rejects_unfinished_or_wrong_revision(self):
        draft = self.draft()
        request_identity(self.repo, "alice", draft["id"])
        with self.assertRaises(RuleError):
            approve_identity(self.repo, "alice", draft["id"], self.photo["id"])

    def test_approval_binds_to_exact_result_and_is_idempotent(self):
        draft = self.draft()
        job = request_identity(self.repo, "alice", draft["id"])
        result = self.repo.save(
            record("asset", "alice", key="output.png", purpose="identity"))
        self.repo.save({**job, "state": "completed",
                       "output_id": result["id"]}, job["version"])
        with self.assertRaises(RuleError):
            approve_identity(self.repo, "alice", draft["id"], self.photo["id"])
        approved = approve_identity(
            self.repo, "alice", draft["id"], result["id"])
        repeated = approve_identity(
            self.repo, "alice", draft["id"], result["id"])
        self.assertEqual(approved["version"], repeated["version"])
        self.assertEqual(approved["identity_id"], result["id"])

    def test_customer_cannot_read_other_customer_draft(self):
        draft = self.draft()
        with self.assertRaises(RuleError):
            owned(self.repo, draft["id"], "bob", "draft")

    def test_stale_update_cannot_overwrite_approval(self):
        draft = self.draft()
        self.repo.save({**draft, "state": "identity_approved"},
                       draft["version"])
        with self.assertRaises(Conflict):
            self.repo.save({**draft, "state": "draft"}, draft["version"])

    def test_future_workers_cannot_double_claim_job(self):
        draft = self.draft()
        request_identity(self.repo, "alice", draft["id"])
        with ThreadPoolExecutor(max_workers=8) as pool:
            claims = list(pool.map(lambda _: claim_job(self.repo), range(8)))
        self.assertEqual(sum(c is not None for c in claims), 1)

    def test_private_storage_blocks_traversal(self):
        storage = LocalStorage(Path(self.temp.name)/"assets")
        with self.assertRaises(ValueError):
            storage.get("../db.sqlite3")
        with self.assertRaises(ValueError):
            storage.get(str(Path(self.temp.name)/"db.sqlite3"))

    def test_prompt_preserves_approved_identity_attributes(self):
        prompt = build_prompt(self.draft())
        for phrase in ("skin tone", "hair length", "hairstyle", "age", "not a finished book page"):
            self.assertIn(phrase, prompt)
        self.assertNotIn(self.payload["name"].strip(), prompt)


if __name__ == "__main__":
    unittest.main()
