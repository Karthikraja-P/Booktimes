import copy
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from app.repositories.records import SQLiteRepository, Conflict
from app.services.administration import books, save_book, create_template, activate_template, correction, retry_job
from app.services.orders import create_order, replace_page, approve_book, final_allowed, advance
from app.services.personalization import record, RuleError
from app.services.commerce import verify_payment, create_shipment


class Administration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = SQLiteRepository(Path(self.temp.name) / "records.db")
        self.original = self.repo.save(record("asset", "system", purpose="template", key="source.png", width=600, height=600))
        book = books(self.repo)[0]
        fields = ("id", "version", "title", "ta", "description", "collection", "age", "color", "symbol", "languages", "styles", "active", "available", "prices", "shipping_minor")
        self.payload = {k: copy.deepcopy(book[k]) for k in fields}
        self.payload["prices"] = {"pdf": 10000, "hardcover": 50000}
        save_book(self.repo, copy.deepcopy(self.payload))
        self.template = create_template(self.repo, {"book_id": book["id"], "label": "Revision one", "trim_width_mm": 50, "trim_height_mm": 50, "bleed_mm": 0, "pages": [{"number": 1, "asset_id": self.original["id"], "masks": {}}]})
        activate_template(self.repo, self.template["id"])
        self.identity = self.repo.save(record("asset", "alice", purpose="identity", key="identity.png"))
        self.draft = self.repo.save(record("draft", "alice", book_id=book["id"], name="Synthetic", language="ta", pronouns="they", state="identity_approved", identity_id=self.identity["id"]))
        self.job = record("job", "alice", draft_id=self.draft["id"], state="completed", output_id=self.identity["id"])
        self.job["id"] = "identity_" + self.draft["id"]
        self.job = self.repo.save(self.job)
        self.buyer = {"name": "Synthetic Buyer", "email": "test@example.test", "phone": "9999999999", "address": "Test address", "city": "Test City", "state": "Test State", "pincode": "600001"}

    def tearDown(self):
        self.temp.cleanup()

    def order(self, fmt="pdf"):
        return create_order(self.repo, "alice", {"draft_id": self.draft["id"], "format": fmt, "buyer": self.buyer})

    def ready(self, fmt="pdf", payment="paid"):
        order = self.order(fmt)
        return self.repo.save({**order, "state": "preview_ready", "payment_state": payment, "preview_pdf_id": "preview", "final_pdf_id": "final", "minimum_dpi": 300}, order["version"])

    def test_price_is_frozen_on_order_when_catalogue_changes(self):
        order = self.order()
        self.assertEqual(order["total_minor"], 10000)
        current = books(self.repo)[0]
        self.payload.update(version=current["version"], prices={"pdf": 20000})
        save_book(self.repo, copy.deepcopy(self.payload))
        self.assertEqual(self.repo.get(order["id"])["total_minor"], 10000)

    def test_stale_book_save_cannot_overwrite_new_pricing(self):
        with self.assertRaises(RuleError):
            save_book(self.repo, copy.deepcopy(self.payload))

    def test_order_template_is_an_immutable_snapshot(self):
        order = self.order()
        second = create_template(self.repo, {**{k: self.template[k] for k in ("book_id", "trim_width_mm", "trim_height_mm", "bleed_mm", "pages")}, "label": "Revision two"})
        activate_template(self.repo, second["id"])
        self.assertEqual(self.repo.get(order["id"])["template_id"], self.template["id"])

    def test_template_rejects_another_customers_photo(self):
        with self.assertRaises(RuleError):
            create_template(self.repo, {"book_id": self.payload["id"], "label": "Bad", "pages": [{"number": 1, "asset_id": self.identity["id"]}]})

    def test_template_rejects_gaps_and_different_mask_dimensions(self):
        for pages in ([{"number": 2, "asset_id": self.original["id"]}], [{"number": 1, "asset_id": self.original["id"], "masks": {"MAIN_CHILD": "missing"}}]):
            with self.assertRaises(RuleError):
                create_template(self.repo, {"book_id": self.payload["id"], "label": "Bad", "pages": pages})

    def test_other_customer_cannot_order_from_draft(self):
        with self.assertRaises(RuleError):
            create_order(self.repo, "bob", {"draft_id": self.draft["id"], "format": "pdf", "buyer": self.buyer})

    def test_concurrent_order_requests_are_deduplicated(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            values = list(pool.map(lambda _: self.order(), range(8)))
        self.assertEqual(len({o["id"] for o in values}), 1)

    def test_customer_and_admin_approval_are_separate(self):
        order = self.ready()
        order = approve_book(self.repo, order, order["revision"])
        self.assertFalse(final_allowed(order))
        order = approve_book(self.repo, order, order["revision"], operator=True)
        self.assertTrue(final_allowed(order))

    def test_page_change_revokes_both_approvals_and_old_pdf(self):
        order = self.ready()
        order = approve_book(self.repo, order, order["revision"])
        order = approve_book(self.repo, order, order["revision"], operator=True)
        page = self.repo.save(record("asset", "alice", key="page.png", purpose="book_page", order_id=order["id"]))
        changed = replace_page(self.repo, order, 1, page)
        self.assertIsNone(changed["customer_approved_revision"])
        self.assertIsNone(changed["admin_approved_revision"])
        self.assertIsNone(changed["final_pdf_id"])
        self.assertFalse(final_allowed(changed))

    def test_old_revision_cannot_be_approved(self):
        order = self.ready()
        with self.assertRaises(RuleError):
            approve_book(self.repo, order, order["revision"] - 1)

    def test_unpaid_order_cannot_enter_production(self):
        order = self.ready("hardcover", "pending")
        order = approve_book(self.repo, order, order["revision"])
        order = approve_book(self.repo, order, order["revision"], operator=True)
        with self.assertRaises(RuleError):
            advance(self.repo, order, "print_ready")

    def test_low_resolution_print_is_blocked(self):
        order = self.ready("hardcover")
        order = approve_book(self.repo, order, order["revision"])
        order = approve_book(self.repo, order, order["revision"], operator=True)
        with self.assertRaises(RuleError):
            advance(self.repo, {**order, "minimum_dpi": 150}, "print_ready")

    def test_character_correction_invalidates_old_identity(self):
        changed = correction(self.repo, self.draft, "Preserve the hairstyle")
        self.assertEqual(changed["state"], "correction_requested")
        self.assertIsNone(self.repo.get(self.draft["id"])["identity_id"])
        requeued = retry_job(self.repo, changed["id"], "Operator accepted correction")
        self.assertEqual(requeued["state"], "queued")

    def test_provider_amount_mismatch_never_marks_paid(self):
        order = self.order()
        class Provider:
            environment = "production"
            def status(self, _): return {"state": "COMPLETED", "amount": 1, "orderId": "provider"}
        with self.assertRaises(RuleError):
            verify_payment(self.repo, order, Provider())
        self.assertEqual(self.repo.get(order["id"])["payment_state"], "pending")

    def test_sandbox_payment_cannot_unlock_fulfillment(self):
        order = self.order()
        class Provider:
            environment = "sandbox"
            def status(self, _): return {"state": "COMPLETED", "amount": 10000, "orderId": "provider"}
        checked = verify_payment(self.repo, order, Provider())
        self.assertEqual(checked["payment_state"], "test_paid")
        self.assertFalse(final_allowed(checked))

    def test_shipping_gate_rejects_unprinted_orders_without_provider_call(self):
        class Provider:
            def create(self, *_): raise AssertionError("Must not call provider")
        with self.assertRaises(RuleError):
            create_shipment(self.repo, self.order("hardcover"), Provider(), {})

    def test_cancelled_order_cannot_download_final(self):
        order = self.ready()
        order = approve_book(self.repo, order, order["revision"])
        order = approve_book(self.repo, order, order["revision"], operator=True)
        self.assertFalse(final_allowed(advance(self.repo, order, "cancelled")))


if __name__ == "__main__":
    unittest.main()
