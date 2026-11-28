"""File upload handling with security checks."""
import os
import re
import uuid
from pathlib import Path

from flask import current_app
from PIL import Image, ImageOps

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "svg"}
SVG_ONLY_EXTENSIONS = {"svg"}
MAX_IMAGE_WIDTH = 1600
THUMBNAIL_SIZE = (400, 300)


def _allowed_ext(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in ALLOWED_EXTENSIONS


def _secure_name(filename: str) -> str:
    """Return a UUID-based filename preserving the extension."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return f"{uuid.uuid4().hex}.{ext}" if ext else uuid.uuid4().hex


def _sanitize_svg(content: str) -> str:
    """Strip dangerous content from SVGs."""
    content = re.sub(r"<script\b[^>]*>.*?</script>", "", content, flags=re.IGNORECASE | re.DOTALL)
    content = re.sub(r"\son\w+\s*=", " data-removed=", content, flags=re.IGNORECASE)
    content = re.sub(r"javascript:", "removed:", content, flags=re.IGNORECASE)
    return content


def save_upload(file_storage, upload_type: str, filename: str | None = None) -> str | None:
    """Save an uploaded file to static/uploads/<upload_type>/ and return the relative path."""
    if not file_storage or not file_storage.filename:
        return None
    original = file_storage.filename
    if not _allowed_ext(original):
        raise ValueError(f"File type not allowed: {original}")
    if len(original) > 255:
        raise ValueError("Filename too long")

    upload_dir = Path(current_app.config["UPLOAD_DIR"]) / upload_type
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = original.rsplit(".", 1)[-1].lower() if "." in original else ""
    new_name = f"{uuid.uuid4().hex}.{ext}" if ext else uuid.uuid4().hex
    dest = upload_dir / new_name

    if ext == "svg":
        content = file_storage.read().decode("utf-8", errors="ignore")
        content = _sanitize_svg(content)
        dest.write_text(content, encoding="utf-8")
    else:
        file_storage.save(str(dest))
        try:
            img = Image.open(dest)
            img.verify()
            # Convert to webp if large
            img = Image.open(dest)
            img = ImageOps.exif_transpose(img)
            if img.width > MAX_IMAGE_WIDTH:
                ratio = MAX_IMAGE_WIDTH / img.width
                img = img.resize((MAX_IMAGE_WIDTH, int(img.height * ratio)), Image.LANCZOS)
            if img.mode in ("RGBA", "P", "LA"):
                img = img.convert("RGB")
            webp_path = dest.with_suffix(".webp")
            img.save(webp_path, "WEBP", quality=85)
            # Remove original raster
            os.remove(dest)
            new_name = webp_path.name
            dest = webp_path
        except Exception as e:
            current_app.logger.warning(f"Image processing failed for {dest}: {e}")
            os.remove(dest)
            raise ValueError("Invalid image file")

    rel = str(dest.relative_to(current_app.config["UPLOAD_DIR"])).replace("\\", "/")
    return f"uploads/{upload_type}/{new_name}"


def delete_file(rel_path: str) -> bool:
    """Delete a file from the uploads directory."""
    if not rel_path:
        return False
    abs_path = Path(current_app.config["UPLOAD_DIR"]) / rel_path
    if abs_path.exists():
        abs_path.unlink()
        return True
    return False


def get_file_url(rel_path: str) -> str:
    """Return a URL for a relative path under static/."""
    if not rel_path:
        return ""
    return f"/static/{rel_path}"