"""The shared photo rules: gallery crop-to-fill framing and EXIF rotation."""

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


def is_teal(pixel):
    r, g, b = pixel
    return abs(r - 15) < 12 and abs(g - 118) < 12 and abs(b - 110) < 12


@pytest.mark.parametrize("size", [(300, 600), (600, 300), (400, 400), (1200, 900)])
def test_every_gallery_upload_becomes_exactly_1200_by_900_jpeg(size):
    content = read_gallery_photo(upload_from(Image.new("RGB", size, (15, 118, 110))))
    result = open_result(content)

    assert content.name == "photo.jpg"
    assert result.size == (1200, 900)


def test_tall_picture_is_cropped_from_the_top_and_fills_the_frame():
    # 300 x 600: red top third, green middle, blue bottom third.
    image = Image.new("RGB", (300, 600), (0, 200, 0))
    for x in range(300):
        for y in range(600):
            if y < 200:
                image.putpixel((x, y), (255, 0, 0))
            elif y >= 400:
                image.putpixel((x, y), (0, 0, 255))
    result = open_result(read_gallery_photo(upload_from(image)))

    # Crop-to-fill keeps the upper 4:3 band (y 45..270): red at the top,
    # green below; the blue bottom is trimmed and there are no side bars.
    assert result.size == (1200, 900)
    assert is_red(result.getpixel((600, 10)))
    assert is_red(result.getpixel((5, 5)))
    assert is_red(result.getpixel((1195, 5)))
    assert is_green(result.getpixel((600, 890)))
    assert is_green(result.getpixel((5, 895)))
    assert is_green(result.getpixel((1195, 895)))


def test_tall_picture_has_no_blurred_or_darkened_side_bars():
    result = open_result(
        read_gallery_photo(upload_from(Image.new("RGB", (300, 600), (255, 255, 255))))
    )

    for point in ((5, 450), (1195, 450), (600, 450), (600, 10), (600, 890)):
        r, g, b = result.getpixel(point)
        assert min(r, g, b) >= 235


def test_wide_picture_is_cropped_from_the_sides_and_fills_the_frame():
    # 1200 x 300: red left quarter, green middle half, blue right quarter.
    image = Image.new("RGB", (1200, 300), (0, 200, 0))
    for x in range(1200):
        for y in range(300):
            if x < 300:
                image.putpixel((x, y), (255, 0, 0))
            elif x >= 900:
                image.putpixel((x, y), (0, 0, 255))
    result = open_result(read_gallery_photo(upload_from(image)))

    # Crop-to-fill keeps only the middle (x 400..800): all green, no bands.
    for point in ((5, 5), (1195, 5), (5, 895), (600, 450), (1195, 895)):
        assert is_green(result.getpixel(point))


def test_a_4x3_picture_fills_the_frame_with_no_bars():
    content = read_gallery_photo(upload_from(Image.new("RGB", (800, 600), (15, 118, 110))))
    result = open_result(content)

    for point in ((5, 5), (1195, 5), (5, 895), (1195, 895), (600, 450)):
        assert is_teal(result.getpixel(point))


def test_a_small_picture_is_scaled_up_to_fill_the_frame():
    result = open_result(
        read_gallery_photo(upload_from(Image.new("RGB", (160, 120), (15, 118, 110))))
    )

    assert result.size == (1200, 900)
    assert is_teal(result.getpixel((5, 5)))
    assert is_teal(result.getpixel((1195, 895)))


def test_a_sideways_phone_photo_is_turned_upright_before_cropping():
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

    # Upright, the red (formerly left) half is the top half, so the top-biased
    # 4:3 crop is all red; if it had stayed sideways, blue would show.
    framed = open_result(read_gallery_photo(upload))
    assert framed.size == (1200, 900)
    assert is_red(framed.getpixel((600, 10)))
    assert is_red(framed.getpixel((600, 890)))
    assert is_red(framed.getpixel((5, 895)))
