from io import BytesIO
import warnings
from PIL import Image, ImageOps, UnidentifiedImageError
from .personalization import RuleError

MAX_BYTES = 8 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 20_000_000


def normalize_image(raw):
    if not raw or len(raw) > MAX_BYTES:
        raise RuleError("INVALID_FILE_SIZE",
                        "Choose a JPEG or PNG photo under 8 MB.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(raw)) as image:
                if image.format not in ("PNG", "JPEG"):
                    raise RuleError("INVALID_FILE_TYPE",
                                    "Only JPEG and PNG photos are supported.")
                image.load()
                if min(image.size) < 256:
                    raise RuleError(
                        "IMAGE_TOO_SMALL", "Use a photo at least 256 pixels wide and high.")
                image = ImageOps.exif_transpose(image).convert("RGB")
                image.thumbnail((2048, 2048))
                output = BytesIO()
                image.save(output, format="PNG")
                return output.getvalue()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning, ValueError) as exc:
        raise RuleError(
            "INVALID_IMAGE", "This photo could not be opened. Try a different JPEG or PNG.") from exc
