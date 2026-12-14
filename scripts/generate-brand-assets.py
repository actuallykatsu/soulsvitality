#!/usr/bin/env python3
"""Build grain, favicon, apple-touch icon, and the Open Graph image from assets/logo.png.

Replace assets/logo.png, then run this script from the repo root:

    python3 scripts/generate-brand-assets.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
LOGO = ROOT / "assets" / "logo.png"
FONTS = Path(__file__).resolve().parent / "fonts"
OUT = ROOT / "assets"

BG = (8, 7, 6, 255)
BONE = (243, 236, 223, 255)
RUST = (216, 58, 34, 255)
BONE_DIM = (196, 184, 164, 255)


def trim_alpha(im: Image.Image, threshold: int = 16) -> Image.Image:
    im = im.convert("RGBA")
    mask = im.getchannel("A").point(lambda p: 255 if p > threshold else 0)
    bbox = mask.getbbox()
    if not bbox:
        return im
    return im.crop(bbox)


def fit_square(im: Image.Image, size: int, pad_ratio: float = 0.1) -> Image.Image:
    trimmed = trim_alpha(im)
    inner = max(1, int(size * (1 - pad_ratio * 2)))
    tw, th = trimmed.size
    scale = inner / max(tw, th)
    resized = trimmed.resize(
        (max(1, int(tw * scale)), max(1, int(th * scale))),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", (size, size), BG)
    x = (size - resized.width) // 2
    y = (size - resized.height) // 2
    canvas.paste(resized, (x, y), resized)
    return canvas


def grain(size: int = 256) -> Image.Image:
    # High-frequency noise tile. The page animates it at low opacity.
    import random

    rng = random.Random(7)
    img = Image.new("L", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            n = rng.randrange(256)
            # Bias toward mid-gray so the overlay stays grain, not blotches.
            px[x, y] = 70 + (n * 140 // 255)
    return img


def radial_glow(size, color, strength=0.55) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    px = img.load()
    cx, cy = w * 0.32, h * 0.52
    max_r = w * 0.42
    cr, cg, cb = color[:3]
    for y in range(h):
        dy = (y - cy) / max_r
        for x in range(w):
            dx = (x - cx) / max_r
            d = (dx * dx + dy * dy) ** 0.5
            if d >= 1:
                continue
            a = int(255 * strength * (1 - d) ** 2)
            px[x, y] = (cr, cg, cb, a)
    return img.filter(ImageFilter.GaussianBlur(18))


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    return int(draw.textlength(text, font=font))


def fit_font(draw, text, path, start, minimum, max_width):
    size = start
    while size > minimum:
        font = ImageFont.truetype(str(path), size)
        if text_width(draw, text, font) <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(str(path), minimum)


def open_graph(logo: Image.Image) -> Image.Image:
    w, h = 1200, 630
    canvas = Image.new("RGBA", (w, h), BG)
    canvas.alpha_composite(radial_glow((w, h), RUST, 0.7))

    trimmed = trim_alpha(logo)
    target_h = 500
    scale = target_h / trimmed.height
    mark = trimmed.resize(
        (max(1, int(trimmed.width * scale)), target_h),
        Image.Resampling.LANCZOS,
    )
    canvas.paste(mark, (64, (h - mark.height) // 2), mark)

    draw = ImageDraw.Draw(canvas)
    bebas = FONTS / "BebasNeue-Regular.ttf"
    barlow = FONTS / "BarlowCondensed-SemiBold.ttf"
    left = 560
    right = 1140
    max_w = right - left

    line1 = "SOUL'S"
    line2 = "VITALITY"
    font1 = fit_font(draw, line1, bebas, 118, 64, max_w)
    font2 = fit_font(draw, line2, bebas, 118, 64, max_w)
    # Misregistered rust print, then bone ink.
    y = 168
    for line, font in ((line1, font1), (line2, font2)):
        draw.text((left + 5, y + 2), line, font=font, fill=(216, 58, 34, 210))
        draw.text((left, y), line, font=font, fill=BONE)
        y += int(font.size * 0.86)

    rule_y = y + 18
    draw.rectangle((left, rule_y, left + 220, rule_y + 6), fill=RUST)

    tag = "SHOW UP.  LIFT HEAVY.  STAY VITAL."
    tag_font = fit_font(draw, tag, barlow, 32, 18, max_w)
    draw.text((left, rule_y + 28), tag, font=tag_font, fill=BONE_DIM)

    handle_font = ImageFont.truetype(str(barlow), 28)
    draw.text((left, 548), "@SOULSVITALITY", font=handle_font, fill=RUST)

    # Poster frame.
    frame = ImageDraw.Draw(canvas)
    frame.rectangle((18, 18, w - 19, h - 19), outline=(243, 236, 223, 90), width=2)
    frame.rectangle((28, 28, w - 29, h - 29), outline=(216, 58, 34, 160), width=2)
    return canvas.convert("RGB")


def main() -> None:
    if not LOGO.exists():
        raise SystemExit(f"Missing logo: {LOGO}")
    logo = Image.open(LOGO).convert("RGBA")
    OUT.mkdir(parents=True, exist_ok=True)

    grain(256).save(OUT / "grain.png", optimize=True)

    icon32 = fit_square(logo, 32, 0.08)
    icon16 = fit_square(logo, 16, 0.06)
    icon32.save(OUT / "favicon-32.png", optimize=True)
    icon16.save(OUT / "favicon-16.png", optimize=True)
    icon32.save(
        OUT / "favicon.ico",
        format="ICO",
        sizes=[(16, 16), (32, 32)],
        append_images=[icon16],
    )

    fit_square(logo, 180, 0.12).convert("RGB").save(
        OUT / "apple-touch-icon.png", optimize=True
    )
    open_graph(logo).save(OUT / "og.png", optimize=True, quality=86)
    print("wrote grain, favicon, apple-touch icon, og.png")


if __name__ == "__main__":
    main()
