from pathlib import Path
from PIL import Image
import convert_clock_bg


ROOT = Path(__file__).parent


def test_wallpaper_is_self_contained():
    # Project no longer depends on an external image path: at least one image
    # must live inside wallpapers/, and no-arg conversion must resolve to it.
    images = convert_clock_bg._wallpapers_images()
    assert images, "put at least one image in wallpapers/"
    resolved = convert_clock_bg.resolve_src(None)
    assert resolved.exists()
    assert resolved.parent.name == "wallpapers"


def test_clock_background_generated():
    convert_clock_bg.main()
    assert (ROOT / "clock_bg.h").exists()
    assert Image.open(ROOT / "clock_bg_preview.png").size == (320, 240)


def test_bare_filename_resolves_into_wallpapers():
    img = convert_clock_bg._wallpapers_images()[0]
    resolved = convert_clock_bg.resolve_src(img.name)
    assert resolved == img


def test_contain_fit_produces_full_canvas():
    img = convert_clock_bg._wallpapers_images()[0]
    canvas = convert_clock_bg.render_canvas(img, fit="contain", bg=(255, 255, 255))
    assert canvas.size == (320, 240)


def test_arduino_sketch_has_required_files_and_byte_swap():
    ino = ROOT / "AnimeDesktopClock.ino"
    assert ino.exists()
    assert (ROOT / "clock_bg.h").exists()
    assert ino.parent == ROOT, "clock_bg.h must sit beside the .ino sketch file"

    text = ino.read_text(encoding="utf-8")
    assert '#include "clock_bg.h"' in text
    assert "tft.setSwapBytes(true)" in text
    assert "tft.color565(214, 216, 210)" in text
    assert "tft.color565(166, 170, 164)" in text
    assert "const int TIME_CENTER_X = 276;" in text
    assert "const int DIGIT_W = 28;" in text
    assert "const int DIGIT_GAP = 8;" in text
    assert "const int TIME_FONT = 6;" in text
    assert "TIME_CENTER_X" in text
    assert "TIME_GROUP_CENTER_Y" in text
    assert "const int TIME_ROW_GAP = 52;" in text
    assert "drawTwoDigitsCentered(hh, TIME_CENTER_X, TIME_GROUP_CENTER_Y - TIME_ROW_GAP / 2)" in text
    assert "drawTwoDigitsCentered(mm, TIME_CENTER_X, TIME_GROUP_CENTER_Y + TIME_ROW_GAP / 2)" in text
    assert "drawDigitInCell(s[0], leftX, centerY)" in text
    assert "drawDigitInCell(s[1], leftX + DIGIT_W + DIGIT_GAP, centerY)" in text
    assert "tft.setTextFont(TIME_FONT)" in text
    assert "tft.setTextDatum(MC_DATUM)" in text


def test_every_digit_centered():
    import verify_digit_alignment as v

    center_x = 276
    tens_left, ones_left = v.pair_layout(center_x)
    assert v.cell_center_x(tens_left) < center_x
    assert v.cell_center_x(ones_left) > center_x
    assert abs((v.cell_center_x(tens_left) + v.cell_center_x(ones_left)) / 2 - center_x) < 0.001


if __name__ == "__main__":
    test_wallpaper_is_self_contained()
    test_clock_background_generated()
    test_bare_filename_resolves_into_wallpapers()
    test_contain_fit_produces_full_canvas()
    test_arduino_sketch_has_required_files_and_byte_swap()
    test_every_digit_centered()
    print("OK")
