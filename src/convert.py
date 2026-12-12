"""HEIC/HEIF -> JPEG conversion for photo albums."""

import io
from pathlib import Path

from PIL import Image, ImageCms
from pillow_heif import register_heif_opener

register_heif_opener()

EXTENSIONS = {".heic", ".heif"}
MAX_EDGE = 4032  # iPhone 12 MP native width; ~34 cm at 300 dpi
QUALITY = 90
OUT_DIR = "jpeg"

SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
SRGB_BYTES = SRGB.tobytes()


def collect(paths):
    """Expand files and folders (not recursive) into a sorted list of HEIC files."""
    files = []
    for p in map(Path, paths):
        if p.is_dir():
            files += [f for f in p.iterdir() if f.is_file() and f.suffix.lower() in EXTENSIONS]
        elif p.is_file() and p.suffix.lower() in EXTENSIONS:
            files.append(p)
    return sorted(set(files))


def convert_file(src):
    """Convert one file into <its folder>/jpeg/<name>.jpg. Returns (status, output path)."""
    src = Path(src)
    dst = src.parent / OUT_DIR / (src.stem + ".jpg")
    if dst.exists():
        return "skipped", dst

    # pillow-heif applies the HEIF rotation to the pixels and resets EXIF orientation to 1.
    with Image.open(src) as im:
        info = dict(im.info)
        im = im.convert("RGB")

    icc = info.get("icc_profile")
    if icc:
        im = ImageCms.profileToProfile(im, io.BytesIO(icc), SRGB, outputMode="RGB")

    im.thumbnail((MAX_EDGE, MAX_EDGE), Image.Resampling.LANCZOS)

    dst.parent.mkdir(exist_ok=True)
    tmp = dst.with_suffix(".jpg.part")
    im.save(tmp, "JPEG", quality=QUALITY, optimize=True, icc_profile=SRGB_BYTES,
            exif=info.get("exif") or b"", xmp=info.get("xmp") or b"")
    tmp.replace(dst)
    return "converted", dst
