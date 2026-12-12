from PIL import Image, ImageCms

import convert


def make_heic(path, size, exif_orientation=None, icc=None):
    im = Image.new("RGB", size, (200, 30, 30))
    kwargs = {}
    if exif_orientation:
        exif = Image.Exif()
        exif[0x0112] = exif_orientation
        exif[0x010F] = "Apple"
        kwargs["exif"] = exif.tobytes()
    if icc:
        kwargs["icc_profile"] = icc
    im.save(path, "HEIF", quality=90, **kwargs)
    return path


def test_rotation_metadata_and_output_folder(tmp_path):
    src = make_heic(tmp_path / "IMG_0001.HEIC", (400, 200), exif_orientation=6)
    status, dst = convert.convert_file(src)
    assert status == "converted"
    assert dst == tmp_path / "jpeg" / "IMG_0001.jpg"
    with Image.open(dst) as out:
        assert out.format == "JPEG"
        assert out.size == (200, 400)  # rotated once, not twice
        exif = out.getexif()
        assert exif[0x0112] == 1
        assert exif[0x010F] == "Apple"
        assert out.info["icc_profile"] == convert.SRGB_BYTES


def test_icc_conversion_and_resize(tmp_path):
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    src = make_heic(tmp_path / "big.heic", (5000, 3000), icc=icc)
    _, dst = convert.convert_file(src)
    with Image.open(dst) as out:
        assert max(out.size) == convert.MAX_EDGE
        assert out.size == (4032, 2419)


def test_skip_existing_and_collect(tmp_path):
    src = make_heic(tmp_path / "a.heic", (64, 64))
    (tmp_path / "note.txt").write_text("x")
    (tmp_path / "sub").mkdir()
    make_heic(tmp_path / "sub" / "b.heic", (64, 64))
    assert convert.collect([tmp_path]) == [src]  # not recursive, HEIC only
    assert convert.convert_file(src)[0] == "converted"
    assert convert.convert_file(src)[0] == "skipped"
