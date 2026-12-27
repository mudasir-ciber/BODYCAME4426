#!/usr/bin/env python3
"""
Viral 1280x720 Bodycam Thumbnail Generator (2 Distinct A/B Options per Language).
Follows high-CTR bodycam thumbnail rules:
  - Real enhanced high-emotion bodycam frame (zero plastic AI faces, zero source watermarks!)
  - Crisp White + Yellow bold ALL-CAPS quote (3-5 words max, thick black stroke + shadow)
  - Optional Red Circle target highlight OR authentic REC viewfinder corner brackets
  - Zero real names, zero city names!

Usage:
  python tools/make_thumbnails.py --config <thumbs_cfg.json>
"""
import argparse, json, pathlib, subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_BLACK = str(ROOT / "assets" / "fonts" / "Montserrat-Black.ttf")


def extract_frame(video, sec, crop, out_jpg):
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-ss", str(sec), "-i", str(video),
        "-vf", f"{crop},scale=1280:720:flags=lanczos", "-frames:v", "1", "-q:v", "2", str(out_jpg)
    ], check=True)


def draw_outlined_text(dr, xy, text, font, fill, stroke_w=10):
    x, y = xy
    # Heavy soft drop shadow
    dr.text((x + 6, y + 7), text, font=font, fill=(0, 0, 0, 210), stroke_width=stroke_w + 2, stroke_fill=(0, 0, 0, 200))
    dr.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=(0, 0, 0, 255))


def render_thumb(cfg):
    raw_jpg = pathlib.Path(cfg["out"]).with_suffix(".raw.jpg")
    raw_jpg.parent.mkdir(parents=True, exist_ok=True)
    extract_frame(cfg["video"], cfg["sec"], cfg.get("crop", "crop=1568:882:176:0"), raw_jpg)
    im = Image.open(raw_jpg).convert("RGB")
    raw_jpg.unlink(missing_ok=True)

    # Punchy broadcast enhancement (crisp daylight/night pop)
    im = ImageEnhance.Contrast(im).enhance(1.18)
    im = ImageEnhance.Color(im).enhance(1.16)
    im = ImageEnhance.Sharpness(im).enhance(1.25)

    # Subtle side gradient behind text side so words pop effortlessly on mobile
    side = cfg.get("text_side", "left")
    grad = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    gdr = ImageDraw.Draw(grad)
    if side == "left":
        for x in range(620):
            a = int(175 * (1 - x / 620) ** 1.4)
            gdr.line([(x, 0), (x, 720)], fill=(0, 0, 0, a))
    else:
        for x in range(660, 1280):
            a = int(175 * ((x - 660) / 620) ** 1.4)
            gdr.line([(x, 0), (x, 720)], fill=(0, 0, 0, a))
    im = Image.alpha_composite(im.convert("RGBA"), grad)
    dr = ImageDraw.Draw(im)

    # Style accents: red target circle or REC viewfinder
    if cfg.get("circle"):
        cx, cy, r = cfg["circle"]
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(245, 32, 32, 245), width=11)
    if cfg.get("rec", False):
        # Corner viewfinder brackets + glowing red REC pill
        c = (255, 255, 255, 220)
        m, L = 28, 48
        for (x1, y1, x2, y2) in [
            (m, m, m + L, m), (m, m, m, m + L),
            (1280 - m - L, m, 1280 - m, m), (1280 - m, m, 1280 - m, m + L),
            (m, 720 - m, m + L, 720 - m), (m, 720 - m - L, m, 720 - m),
            (1280 - m - L, 720 - m, 1280 - m, 720 - m), (1280 - m, 720 - m - L, 1280 - m, 720 - m),
        ]:
            dr.line([(x1, y1), (x2, y2)], fill=c, width=6)
        dr.rounded_rectangle([54, 48, 210, 102], radius=10, fill=(10, 10, 14, 195))
        dr.ellipse([70, 63, 94, 87], fill=(245, 34, 34, 255))
        dr.text((106, 56), "REC", font=ImageFont.truetype(FONT_BLACK, 34), fill=(255, 255, 255, 255))

    # Crisp White + Yellow 2-3 line bold text (12-15% height, zero face overlap!)
    lines = cfg.get("lines", [])
    font_sz = cfg.get("font_size", 86)
    font = ImageFont.truetype(FONT_BLACK, font_sz)
    y_cur = cfg.get("text_y", 190)
    for idx, line in enumerate(lines):
        txt = line["t"].upper() if isinstance(line, dict) else str(line).upper()
        col = line.get("color", "white") if isinstance(line, dict) else ("yellow" if idx == len(lines) - 1 else "white")
        fill = (255, 224, 28, 255) if col == "yellow" else (255, 255, 255, 255)
        tw = dr.textlength(txt, font=font)
        tx = 56 if side == "left" else int(1224 - tw)
        draw_outlined_text(dr, (tx, y_cur), txt, font, fill, stroke_w=10)
        y_cur += int(font_sz * 1.12)

    out_path = pathlib.Path(cfg["out"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(out_path, quality=92, optimize=True)
    print(f"THUMB READY: {out_path} ({out_path.stat().st_size//1024} KB)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    a = ap.parse_args()
    cfgs = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    for c in cfgs:
        render_thumb(c)


if __name__ == "__main__":
    main()
