"""The shared photo rules: gallery 4:3 framing and EXIF upright rotation."""

from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.core.photos import read_gallery_photo, read_photo


def upload_from(image, *, fmt="JPEG", exif=None, name="photo.jpg"):
    buffer = BytesIO()
    if exif is not None:
        image.save(buffer, format=fmt, exif=exif)
    else:
        image.save(buffer, format=fmt)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/jpeg")


def marked_portrait(size=(300, 600)):
    """Red top band, green middle, blue bottom band."""
    image = Image.new("RGB", size, (0, 200, 0))
    band = size[1] // 15
    for x in range(size[0]):
        for y in list(range(band)) + list(range(size[1] - band, size[1])):
            image.putpixel((x, y), (255, 0, 0) if y < band else (0, 0, 255))
    return image


def marked_landscape(size=(1200, 300)):
    """Red left band, green middle, blue right band."""
    image = Image.new("RGB", size, (0, 200, 0))
    band = size[0] // 20
    for y in range(size[1]):
        for x in list(range(band)) + list(range(size[0] - band, size[0])):
            image.putpixel((x, y), (255, 0, 0) if x < band else (0, 0, 255))
    return image


def open_result(content):
    return Image.open(BytesIO(content.read())).convert("RGB")


def is_red(pixel):
    r, g, b = pixel
    return r > 180 and g < 80 and b < 80


def is_bluish(pixel):
    r, g, b = pixel
    return b > 150 and r < 90 and g < 90


def is_green(pixel):
    r, g, b = pixel
    return g > 140 and r < 90 and b < 90


@pytest.mark.parametrize("size", [(300, 600), (600, 300), (400, 400), (1200, 900)])
def test_every_gallery_upload_becomes_exactly_1200_by_900_jpeg(size):
    content = read_gallery_photo(upload_from(Image.new("RGB", size, (15, 118, 110))))
    result = open_result(content)

    assert content.name == "photo.jpg"
    assert result.size == (1200, 900)


def test_tall_picture_keeps_its_top_and_bottom_bands():
    content = read_gallery_photo(upload_from(marked_portrait()))
    result = open_result(content)

    assert result.size == (1200, 900)
    # Whole portrait kept: top band at the top, bottom band at the bottom.
    assert is_red(result.getpixel((600, 15)))
    assert is_green(result.getpixel((600, 450)))
    assert is_bluish(result.getpixel((600, 885)))
    # Sides are the blurred, darkened backdrop (not the foreground colours).
    side = result.getpixel((40, 450))
    assert not is_green(side)
    assert max(side) < 130


def test_wide_picture_keeps_its_left_and_right_bands():
    content = read_gallery_photo(upload_from(marked_landscape()))
    result = open_result(content)

    assert is_red(result.getpixel((40, 450)))
    assert is_green(result.getpixel((600, 450)))
    assert is_bluish(result.getpixel((1160, 450)))


def test_a_4x3_picture_fills_the_frame_with_no_backdrop():
    content = read_gallery_photo(upload_from(Image.new("RGB", (800, 600), (15, 118, 110))))
    result = open_result(content)

    for point in ((5, 5), (1195, 5), (5, 895), (1195, 895)):
        r, g, b = result.getpixel(point)
        assert abs(r - 15) < 12 and abs(g - 118) < 12 and abs(b - 110) < 12


def test_a_sideways_phone_photo_is_turned_upright():
    # Stored pixels: 400 x 200, left half red, right half blue.
    sideways = Image.new("RGB", (400, 200), (0, 0, 255))
    for x in range(200):
        for y in range(200):
            sideways.putpixel((x, y), (255, 0, 0))
    exif = Image.Exif()
    exif[0x0112] = 6  # rotate 90 degrees clockwise to display upright
    upload = upload_from(sideways, exif=exif)

    upright = open_result(read_photo(upload, max_side=512))
    assert upright.size == (200, 400)
    assert is_red(upright.getpixel((100, 30)))
    assert is_bluish(upright.getpixel((100, 370)))

    framed = open_result(read_gallery_photo(upload))
    assert framed.size == (1200, 900)
    assert is_red(framed.getpixel((600, 30)))
    assert is_bluish(framed.getpixel((600, 870)))


def test_a_small_gallery_picture_is_scaled_up_to_fill_its_side():
    content = read_gallery_photo(upload_from(marked_portrait(size=(200, 300))))
    result = open_result(content)

    assert result.size == (1200, 900)
    assert is_red(result.getpixel((600, 10)))
    assert is_bluish(result.getpixel((600, 890)))
