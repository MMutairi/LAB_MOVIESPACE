import warnings
from io import BytesIO
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import (
    SimpleUploadedFile,
    UploadedFile,
)
from PIL import Image, ImageOps

ALLOWED_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP",
}

MAX_PIXELS = 20_000_000


def process_profile_image(
    upload,
    max_size,
    dimensions,
):

    if not isinstance(upload, UploadedFile):
        return upload

    max_bytes = max_size * 1024 * 1024

    if upload.size > max_bytes:

        raise ValidationError(
            f"Image size cannot exceed {max_size} MB."
        )

    try:

        upload.seek(0)

        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning,
            )

            with Image.open(upload) as source:

                if source.format not in ALLOWED_FORMATS:

                    raise ValidationError(
                        "Only JPG, PNG and WebP "
                        "images are allowed."
                    )

                if source.width * source.height > MAX_PIXELS:

                    raise ValidationError(
                        "Image resolution is too large."
                    )

                if getattr(source, "n_frames", 1) != 1:

                    raise ValidationError(
                        "Animated images are not allowed."
                    )

                image = ImageOps.exif_transpose(
                    source
                )

                image.thumbnail(
                    dimensions,
                    Image.Resampling.LANCZOS,
                )

                has_transparency = (
                    "A" in image.getbands()
                    or "transparency" in image.info
                )

                mode = (
                    "RGBA"
                    if has_transparency
                    else "RGB"
                )

                converted = image.convert(mode)

                # Create a fresh image without metadata.

                clean_image = Image.new(
                    mode,
                    converted.size,
                )

                clean_image.paste(converted)

                buffer = BytesIO()

                if has_transparency:

                    clean_image.save(
                        buffer,
                        format="PNG",
                        optimize=True,
                    )

                    extension = "png"
                    content_type = "image/png"

                else:

                    clean_image.save(
                        buffer,
                        format="JPEG",
                        quality=88,
                        optimize=True,
                    )

                    extension = "jpg"
                    content_type = "image/jpeg"

                if buffer.tell() > max_bytes:

                    raise ValidationError(
                        "The processed image is too large."
                    )

                return SimpleUploadedFile(
                    name=f"{uuid4().hex}.{extension}",
                    content=buffer.getvalue(),
                    content_type=content_type,
                )

    except (
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):

        raise ValidationError(
            "Invalid or unsafe image file."
        )