#!/usr/bin/env python3
"""
Step 3 Clean Source Fetcher + Transcript Parser + 9-Frame Watermark/Safety Scout Sheet.
Downloads 1080p MP4 + English auto-captions (.json3) and builds:
  - projects/<project>/clips_raw/bodycam_full.mp4
  - projects/<project>/transcript_by_minute.txt
  - projects/<project>/scout_9frames.jpg (<250 KB for instant watermark/blur audit!)

Usage:
  python tools/fetch_source.py --project "<slug>" --url "<youtube-url>" [--cookies firefox|chrome]
"""
import argparse, json, pathlib, subprocess, sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent


def parse_json3(json3_path, out_txt):
    data = json.loads(json3_path.read_text(encoding="utf-8"))
    segs = []
    for ev in data.get("events", []):
        if "segs" not in ev or "tStartMs" not in ev:
            continue
        txt = "".join(s.get("utf8", "") for s in ev["segs"]).replace("\n", " ").strip()
        if not txt:
            continue
        segs.append((ev["tStartMs"] / 1000.0, txt))

    lines = []
    cur_min = -1
    buf = []
    for t, txt in segs:
        m = int(t // 60)
        if m != cur_min:
            if buf:
                lines.append(" ".join(buf))
            cur_min = m
            lines.append(f"\n=== MINUTE {m:02d}:00 ===")
            buf = [f"[{int(t)}] {txt}"]
        else:
            buf.append(f"[{int(t)}] {txt}")
    if buf:
        lines.append(" ".join(buf))
    out_txt.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return len(segs)


def make_scout_sheet(mp4_path, out_jpg):
    r = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(mp4_path)
    ], capture_output=True, text=True, check=True)
    dur = float(r.stdout.strip())
    times = [round(dur * f, 1) for f in (0.04, 0.12, 0.22, 0.35, 0.48, 0.60, 0.72, 0.84, 0.94)]

    w, h = 440, 248
    canvas = Image.new("RGB", (3 * w, 3 * h), (10, 10, 12))
    dr = ImageDraw.Draw(canvas)
    tmp = out_jpg.parent / "_scout_tmp.jpg"
    for i, t in enumerate(times):
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(mp4_path),
            "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=lanczos", "-q:v", "4", str(tmp)
        ], check=True)
        im = Image.open(tmp).convert("RGB")
        x, y = (i % 3) * w, (i // 3) * h
        canvas.paste(im, (x, y))
        dr.rectangle([x + 6, y + 6, x + 115, y + 26], fill=(0, 0, 0))
        dr.text((x + 10, y + 9), f"t={int(t)}s ({int(t)//60}:{int(t)%60:02d})", fill=(255, 225, 0))
    tmp.unlink(missing_ok=True)
    canvas.save(out_jpg, quality=72, optimize=True)
    return dur, out_jpg.stat().st_size // 1024


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--url", required=True)
    ap.add_argument("--cookies", default=None)
    a = ap.parse_args()

    proj = ROOT / "projects" / a.project
    raw_dir = proj / "clips_raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    mp4 = raw_dir / "bodycam_full.mp4"

    base_cmd = [sys.executable, "-m", "yt_dlp", "-4", "--no-warnings", "--js-runtimes", "node"]
    if a.cookies:
        base_cmd += ["--cookies-from-browser", a.cookies]

    if not mp4.exists():
        print("Downloading 1080p source + English captions...")
        subprocess.run([
            *base_cmd,
            "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/b",
            "--merge-output-format", "mp4",
            "--write-auto-sub", "--write-sub", "--sub-lang", "en", "--sub-format", "json3",
            "-o", str(raw_dir / "bodycam_full.%(ext)s"),
            a.url
        ], check=True)

    json3 = raw_dir / "bodycam_full.en.json3"
    if json3.exists():
        n = parse_json3(json3, proj / "transcript_by_minute.txt")
        print(f"Parsed transcript_by_minute.txt ({n} segments)")
    else:
        print("NOTE: No YouTube json3 captions found; run tools/align_vo.py on bodycam_full.mp4 to transcribe.")

    dur, kb = make_scout_sheet(mp4, proj / "scout_9frames.jpg")
    print(f"Source ready: {dur/60:.1f} min | Scout sheet: {proj / 'scout_9frames.jpg'} ({kb} KB)")


if __name__ == "__main__":
    main()
