from io import BytesIO

from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError

from .config import MAX_BYTES, MAX_PIXELS


def decode_image(data: bytes) -> Image.Image:
    if not data:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Image exceeds 10 MB.")
    try:
        with Image.open(BytesIO(data)) as source:
            if source.format not in {"JPEG", "PNG"}:
                raise HTTPException(415, "Only JPEG and PNG are supported.")
            if source.width * source.height > MAX_PIXELS:
                raise HTTPException(413, "Image exceeds the decoded pixel limit.")
            source.verify()
        # Pillow requires reopening after verify() for full pixel decoding.
        with Image.open(BytesIO(data)) as source:
            oriented = ImageOps.exif_transpose(source)
            if oriented.width < 640 or oriented.height < 480:
                raise HTTPException(422, "Minimum resolution is 640 x 480 pixels.")
            return oriented.convert("RGB")
    except HTTPException:
        raise
    except Image.DecompressionBombError:
        raise HTTPException(413, "Image exceeds the decoded pixel limit.") from None
    except UnidentifiedImageError:
        raise HTTPException(400, "Unrecognized or corrupt image.") from None
    except Exception:
        raise HTTPException(400, "Unable to decode image.") from None
