from io import BytesIO
import warnings
from PIL import Image, ImageOps, UnidentifiedImageError
from .personalization import RuleError

# Leave room for API Gateway/Lambda event encoding and multipart overhead.
MAX_BYTES = 4 * 1024 * 1024
MAX_STORED_BYTES = 4 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 20_000_000


def normalize_image(raw, max_dimension=2048):
    if not raw or len(raw) > MAX_BYTES:
        raise RuleError("INVALID_FILE_SIZE",
                        "Choose a JPEG or PNG photo under 4 MB.")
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
                image.thumbnail((max_dimension, max_dimension))
                while True:
                    output = BytesIO()
                    image.save(output, format="PNG")
                    if output.tell() <= MAX_STORED_BYTES:
                        return output.getvalue()
                    if min(image.size) <= 256:
                        raise RuleError("IMAGE_TOO_LARGE", "Choose a simpler or smaller photo under 4 MB.")
                    image.thumbnail((max(256, int(image.width * 0.8)), max(256, int(image.height * 0.8))))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning, ValueError) as exc:
        raise RuleError(
            "INVALID_IMAGE", "This photo could not be opened. Try a different JPEG or PNG.") from exc
