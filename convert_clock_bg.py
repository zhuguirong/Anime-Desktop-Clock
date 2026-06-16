"""Convert a wallpaper image into the RGB565 header baked into the firmware.

How to replace the background:
    1. Drop your image into the wallpapers/ folder (jpg / png / bmp ... all fine).
    2. Run one of:
         py convert_clock_bg.py                       # use wallpapers/default.png
         py convert_clock_bg.py wallpapers/my.jpg     # use a specific image
         py convert_clock_bg.py my.jpg                # bare name = look in wallpapers/
         py convert_clock_bg.py my.jpg --fit contain  # letterbox instead of crop
    3. Recompile + flash AnimeDesktopClock.ino (clock_bg.h is regenerated in place).

Fit modes:
    cover   (default) fill the 320x240 screen, cropping overflow  -> no borders
    contain             fit the whole image, padding with --bg     -> shows borders
"""
import argparse
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).parent
WALLPAPER_DIR = ROOT / "wallpapers"
DEFAULT_SRC = WALLPAPER_DIR / "default.png"
OUT = ROOT / "clock_bg.h"
PREVIEW = ROOT / "clock_bg_preview.png"
W, H = 320, 240


def rgb565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}


def _wallpapers_images():
    if not WALLPAPER_DIR.exists():
        return []
    return sorted(
        (p for p in WALLPAPER_DIR.iterdir() if p.suffix.lower() in IMAGE_EXTS),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )


def resolve_src(src):
    """Accept a path, a bare filename (looked up in wallpapers/), or None.

    When no image is given, prefer wallpapers/default.png; if that is missing,
    fall back to the most recently modified image in wallpapers/.
    """
    if src is None:
        if DEFAULT_SRC.exists():
            return DEFAULT_SRC
        images = _wallpapers_images()
        if images:
            return images[0]
        raise FileNotFoundError(
            f"No wallpaper found. Put an image in {WALLPAPER_DIR} "
            f"(or pass a path), then rerun."
        )
    p = Path(src)
    if p.exists():
        return p
    candidate = WALLPAPER_DIR / p.name
    if candidate.exists():
        return candidate
    raise FileNotFoundError(
        f"Image not found: {src}\n"
        f"  Looked at: {p.resolve()}\n"
        f"         and: {candidate.resolve()}\n"
        f"  Put the image in {WALLPAPER_DIR} or pass a full path."
    )


def render_canvas(src_path, fit, bg):
    img = ImageOps.exif_transpose(Image.open(src_path).convert("RGB"))
    if fit == "contain":
        fitted = ImageOps.contain(img, (W, H), method=Image.LANCZOS)
        canvas = Image.new("RGB", (W, H), bg)
        canvas.paste(fitted, ((W - fitted.width) // 2, (H - fitted.height) // 2))
        return canvas
    return ImageOps.fit(img, (W, H), method=Image.LANCZOS, centering=(0.5, 0.5))


def write_header(canvas, src_path):
    pixels = [rgb565(*canvas.getpixel((x, y))) for y in range(H) for x in range(W)]
    lines = [
        f"// Auto-generated from {src_path.name} - {W}x{H} RGB565. Do not edit by hand.",
        "#pragma once",
        "#include <stdint.h>",
        f"#define CLOCK_BG_W {W}",
        f"#define CLOCK_BG_H {H}",
        f"const uint16_t clockBg[{W * H}] PROGMEM = {{",
    ]
    row = "  "
    for i, value in enumerate(pixels):
        row += f"0x{value:04X},"
        if (i + 1) % 12 == 0:
            lines.append(row)
            row = "  "
    if row.strip():
        lines.append(row.rstrip(","))
    lines.append("};")
    OUT.write_text("\n".join(lines), encoding="utf-8")


def main(src=None, fit="cover", bg=(255, 255, 255)):
    src_path = resolve_src(src)
    canvas = render_canvas(src_path, fit, bg)
    canvas.save(PREVIEW)
    write_header(canvas, src_path)
    print(f"Source : {src_path}")
    print(f"Fit    : {fit}")
    print(f"Preview: {PREVIEW.name}")
    print(f"Header : {OUT.name} ({OUT.stat().st_size // 1024} KB)")
    print("Done. Recompile and flash AnimeDesktopClock.ino to apply.")


def parse_bg(value):
    parts = value.split(",")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("--bg must be R,G,B e.g. 255,255,255")
    return tuple(max(0, min(255, int(p))) for p in parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate clock_bg.h from a wallpaper image.")
    parser.add_argument("src", nargs="?", default=None,
                        help="Image path or a filename inside wallpapers/ (default: wallpapers/default.png)")
    parser.add_argument("--fit", choices=["cover", "contain"], default="cover",
                        help="cover = fill+crop (default), contain = fit+letterbox")
    parser.add_argument("--bg", type=parse_bg, default=(255, 255, 255),
                        help="Letterbox color for --fit contain, as R,G,B (default 255,255,255)")
    args = parser.parse_args()
    main(src=args.src, fit=args.fit, bg=args.bg)
