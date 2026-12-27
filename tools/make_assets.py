#!/usr/bin/env python3
"""
Generates per-project/channel V6 VIP brand assets:
  1. 8.4px thin black horizontal scanline net (1920x1080 RGBA, 12% opacity)
  2. Localized top-left Cold Open badges (COMING UP / A CONTINUACION / GLEICH ZU SEHEN)
  3. Sleek subtle bottom-center channel watermark PNG (Body-Cam-Leak VIP style, or user's Logo PNG!)

Usage:
  python tools/make_assets.py --out <dir> --channel "UNCASED" --lang en [--logo path/to/logo.png]
"""
import argparse, pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_BLACK = str(ROOT / "assets" / "fonts" / "Montserrat-Black.ttf")
FONT_EXTRA = str(ROOT / "assets" / "fonts" / "Montserrat-ExtraBold.ttf")

BADGE_TEXT = {
    "en": "COMING UP",
    "es": "A CONTINUACIÓN",
    "de": "GLEICH ZU SEHEN",
}


def make_scanline_net(out_path):
    """Static 8.4px thin horizontal black scanline net at 12% opacity."""
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    y = 0.0
    while y < 1080:
        yi = int(round(y))
        dr.line([(0, yi), (1920, yi)], fill=(0, 0, 0, 31), width=1)
        y += 8.4
    im.save(out_path)


def make_coming_up_badge(out_path, lang="en"):
    label = BADGE_TEXT.get(lang.lower(), "COMING UP")
    f = ImageFont.truetype(FONT_BLACK, 26)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(tmp.textlength(label, font=f))
    w = tw + 68
    h = 54
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w - 1, h - 1], radius=10, fill=(14, 16, 22, 205), outline=(255, 255, 255, 55), width=2)
    dr.ellipse([18, 19, 34, 35], fill=(239, 45, 45, 255))
    dr.text((46, 11), label, font=f, fill=(255, 255, 255, 245))
    im.save(out_path)


def make_bottom_watermark(out_path, channel_name="UNCASED", logo_path=None):
    """Subtle centered bottom watermark (Y=1028, ~48% opacity) sitting cleanly beneath floating captions."""
    wm = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(wm)
    f_main = ImageFont.truetype(FONT_BLACK, 25)

    clean = channel_name.strip().upper()
    spaced = " ".join(list(clean)) if len(clean) <= 14 else clean
    tw = dr.textlength(spaced, font=f_main)

    if logo_path and pathlib.Path(logo_path).exists():
        logo = Image.open(logo_path).convert("RGBA")
        lh = 34
        lw = max(16, int(logo.width * (lh / max(1, logo.height))))
        logo = logo.resize((lw, lh), Image.Resampling.LANCZOS)
        # Soften logo opacity to ~58% so it stays subtle & VIP
        r, g, b, a = logo.split()
        a = a.point(lambda p: int(p * 0.58))
        logo = Image.merge("RGBA", (r, g, b, a))
        gap = 12
        total_w = lw + gap + tw
        x0 = int((1920 - total_w) / 2)
        y0 = 1028
        wm.paste(logo, (x0, y0 - 2), logo)
        dr.text((x0 + lw + gap + 2, y0 + 2), spaced, font=f_main, fill=(0, 0, 0, 125))
        dr.text((x0 + lw + gap, y0), spaced, font=f_main, fill=(255, 255, 255, 138))
    else:
        dot_r = 6
        gap = 14
        total_w = dot_r * 2 + gap + tw
        x0 = int((1920 - total_w) / 2)
        y0 = 1028
        dr.ellipse([x0 + 1, y0 + 9 + 1, x0 + dot_r * 2 + 1, y0 + 9 + dot_r * 2 + 1], fill=(0, 0, 0, 110))
        dr.text((x0 + dot_r * 2 + gap + 2, y0 + 2), spaced, font=f_main, fill=(0, 0, 0, 125))
        dr.ellipse([x0, y0 + 9, x0 + dot_r * 2, y0 + 9 + dot_r * 2], fill=(235, 38, 38, 175))
        dr.text((x0 + dot_r * 2 + gap, y0), spaced, font=f_main, fill=(255, 255, 255, 138))

    wm.save(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--channel", default="UNCASED")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--logo", default=None)
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    make_scanline_net(out / "scanline_net_8_4px.png")
    make_coming_up_badge(out / f"badge_coming_up_{a.lang}.png", a.lang)
    make_bottom_watermark(out / f"watermark_{a.lang}.png", a.channel, a.logo)
    print(f"Created V6 brand assets for [{a.lang.upper()}] '{a.channel}' in {out}")


if __name__ == "__main__":
    main()
