"""Compose supplied page artwork into private final and watermarked preview PDFs.

Text, including Tamil, must already be rendered into the supplied page artwork.
The generator never invents a story, face or template artwork.
"""
from io import BytesIO
import time
import math
from .administration import require, audit
from .personalization import RuleError, record
from ..repositories.records import Conflict


def render_book(repo, storage, order):
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    from reportlab.lib.units import mm
    template = require(repo, order["template_id"], "template")
    if order["state"] not in ("processing", "preview_ready"):
        raise RuleError("ORDER_LOCKED", "This book is already in production.", 409)
    expected = {str(p["number"]) for p in template["pages"]}
    if set(order["pages"]) != expected:
        raise RuleError("PAGES_MISSING", "Upload all personalized pages before creating the PDF.", 409)
    width_mm = template["trim_width_mm"] + 2 * template["bleed_mm"]
    height_mm = template["trim_height_mm"] + 2 * template["bleed_mm"]
    width, height = width_mm * mm, height_mm * mm
    final_bytes, preview_bytes = BytesIO(), BytesIO()
    final = canvas.Canvas(final_bytes, pagesize=(width, height), pageCompression=1)
    preview = canvas.Canvas(preview_bytes, pagesize=(width, height), pageCompression=1)
    total = 0
    dpi = 100000
    started = time.monotonic()
    for number in sorted(expected, key=int):
        if time.monotonic() - started > 18:
            raise RuleError("PDF_TIMEOUT", "This book needs a background render. Reduce page file sizes for the current renderer.", 422)
        asset = require(repo, order["pages"][number], "asset")
        if asset["owner"] != order["owner"] or asset.get("order_id") != order["id"]:
            raise RuleError("INVALID_PAGE_ASSET", "A page does not belong to this order.")
        raw = storage.get(asset["key"])
        total += len(raw)
        if total > 20 * 1024 * 1024:
            raise RuleError("PDF_TOO_LARGE", "Keep combined page artwork below 20 MB for the current renderer.")
        image = ImageReader(BytesIO(raw))
        iw, ih = image.getSize()
        if abs(iw / ih - width_mm / height_mm) > 0.02:
            raise RuleError("PAGE_DIMENSIONS", "Page artwork must match the template trim/bleed proportions.")
        dpi = min(dpi, iw / (width_mm / 25.4), ih / (height_mm / 25.4))
        for pdf, watermarked in ((final, False), (preview, True)):
            pdf.setTrimBox((template["bleed_mm"] * mm, template["bleed_mm"] * mm, width - template["bleed_mm"] * mm, height - template["bleed_mm"] * mm))
            pdf.setBleedBox((0, 0, width, height))
            pdf.drawImage(image, 0, 0, width=width, height=height)
            if watermarked:
                pdf.saveState()
                pdf.setFillAlpha(0.35)
                pdf.setFillColorRGB(0.3, 0.3, 0.3)
                pdf.setFont("Helvetica-Bold", max(16, width / 24))
                pdf.translate(width / 2, height / 2)
                pdf.rotate(35)
                pdf.drawCentredString(0, 0, "BOOKTIMES PREVIEW - NOT FOR PRINT")
                pdf.restoreState()
            pdf.showPage()
    final.save()
    preview.save()
    saved = []
    try:
        for purpose, content in (("book_final", final_bytes.getvalue()), ("book_preview", preview_bytes.getvalue())):
            key = storage.put(content, suffix=".pdf", content_type="application/pdf")
            asset = repo.save(record("asset", order["owner"], key=key, purpose=purpose, order_id=order["id"], revision=order["revision"], content_type="application/pdf"))
            saved.append(asset)
        result = repo.save({**order, "state": "preview_ready", "final_pdf_id": saved[0]["id"], "preview_pdf_id": saved[1]["id"], "minimum_dpi": math.floor(dpi * 10) / 10, "customer_approved_revision": None, "admin_approved_revision": None}, order["version"])
    except Exception:
        for asset in saved:
            storage.delete(asset["key"])
            repo.delete(asset["id"])
        raise
    audit(repo, "pdf_rendered", order["id"])
    return result
