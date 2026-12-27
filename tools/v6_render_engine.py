#!/usr/bin/env python3
"""
Universal V6 VIP GPU Video Renderer (BODYCAME4426).
Renders a complete V6 VIP bodycam documentary from a JSON timeline manifest:
  - Cold Open flashes (with COMING UP badge + soft sub-impacts & whooshes + floating Red/White captions)
  - Smooth Animated Glowing Red Date Cards (with shutter + sub-hit + airy whoosh)
  - Narration Blocks over clean muted bodycam + True-3D Manila Case-File Overlays
    with WHISPER-LOW Tactile Foley SFX (volume 0.13-0.16 over -18 LUFS warm matte SFX!)
  - Live Unmuted Bodycam Scenes with Body-Cam-Leak VIP Floating Outline Captions
    (ZERO black box, White=Officer / Vivid Red=Suspect) + Subtle Bottom-Center Brand Watermark
    + 8.4px Thin Scanline Net + 0.00% Source Watermark Crop + 0% Background Music!
  - Lossless shot concat + 2-pass linear -14.5 LUFS broadcast master + Stage 3 QA sheet & audio proofs!

Usage:
  python tools/v6_render_engine.py --manifest <timeline_v6.json>
"""
import argparse, json, os, pathlib, re, subprocess, sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from gpu_detect import get_profile

SFX_DIR = ROOT / "assets" / "sfx"
COMMON_V = ["-profile:v", "high", "-level:v", "4.1", "-r", "30", "-video_track_timescale", "15360"]
COMMON_A = ["-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k"]


def fmt_ass_t(sec):
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_vip_ass(path, entries):
    """Body-Cam-Leak VIP Floating Outline Captions (BorderStyle=1, ZERO black box!)."""
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Officer,Montserrat Black,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1.2,0,1,4.8,2.6,2,140,140,94,1
Style: Suspect,Montserrat Black,58,&H00303BFF,&H00303BFF,&H00000000,&H96000000,-1,0,0,0,100,100,1.2,0,1,4.8,2.6,2,140,140,94,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [hdr]
    entries = sorted(entries, key=lambda x: x["s"])
    for i, it in enumerate(entries):
        s, e = float(it["s"]), float(it["e"])
        if i + 1 < len(entries) and e > float(entries[i + 1]["s"]) - 0.04:
            e = max(s + 0.15, float(entries[i + 1]["s"]) - 0.04)
        style = "Suspect" if it.get("spk", "O").upper().startswith("S") else "Officer"
        lines.append(f"Dialogue: 0,{fmt_ass_t(s)},{fmt_ass_t(e)},{style},,0,0,0,,{it['t'].upper()}\n")
    pathlib.Path(path).write_text("".join(lines), encoding="utf-8")


def esc_sub(p):
    return str(p).replace("\\", "/").replace(":", "\\:")


def run_shot(cmd, out_file, expected_dur):
    if out_file.exists() and out_file.stat().st_size > 100000:
        print(f"  [CACHE] {out_file.name}")
        return
    print(f"  [RENDER] {out_file.name} ({expected_dur:.2f}s)...")
    subprocess.run(cmd, check=True)
    r = subprocess.run([
        "ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
        "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(out_file)
    ], capture_output=True, text=True, check=True)
    got = int(r.stdout.strip())
    exp = int(round(expected_dur * 30))
    if abs(got - exp) > 3:
        raise RuntimeError(f"Frame mismatch on {out_file.name}: got {got}, expected ~{exp}")


def build_stage3_qa(final_mp4, qa_dir):
    qa_dir.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(final_mp4)
    ], capture_output=True, text=True, check=True)
    dur = float(r.stdout.strip())
    marks = [round(dur * f, 1) for f in (0.01, 0.04, 0.08, 0.14, 0.22, 0.32, 0.44, 0.56, 0.68, 0.78, 0.88, 0.96)]
    w, h = 440, 248
    canvas = Image.new("RGB", (3 * w, 4 * h), (10, 10, 12))
    dr = ImageDraw.Draw(canvas)
    tmp = qa_dir / "_f.jpg"
    for i, t in enumerate(marks):
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(final_mp4),
            "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=lanczos", "-q:v", "4", str(tmp)
        ], check=True)
        im = Image.open(tmp).convert("RGB")
        x, y = (i % 3) * w, (i // 3) * h
        canvas.paste(im, (x, y))
        dr.rectangle([x + 6, y + 6, x + 100, y + 25], fill=(0, 0, 0))
        dr.text((x + 10, y + 9), f"T={int(t)//60}:{int(t)%60:02d}", fill=(255, 220, 0))
    tmp.unlink(missing_ok=True)
    sheet = qa_dir / f"stage3_{final_mp4.stem}.jpg"
    canvas.save(sheet, quality=72, optimize=True)

    # 2 compact <75 KB mono audio proofs
    ear1 = qa_dir / f"ear1_{final_mp4.stem}.mp3"
    ear2 = qa_dir / f"ear2_{final_mp4.stem}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "10", "-t", "14", "-i", str(final_mp4), "-ac", "1", "-ar", "22050", "-b:a", "40k", str(ear1)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(max(25, dur * 0.45)), "-t", "14", "-i", str(final_mp4), "-ac", "1", "-ar", "22050", "-b:a", "40k", str(ear2)], check=True)
    print(f"Stage 3 QA saved: {sheet} ({sheet.stat().st_size//1024} KB) + 2 audio proofs.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    a = ap.parse_args()

    M = json.loads(pathlib.Path(a.manifest).read_text(encoding="utf-8"))
    prof = get_profile()
    V_ENC = list(prof["ffmpeg_video_args"])
    print(f"Rendering V6 Master [{M['output']}] using {prof['encoder']}...")

    work = pathlib.Path(M["work_dir"])
    shots_dir = work / "shots"
    subs_dir = work / "subs"
    shots_dir.mkdir(parents=True, exist_ok=True)
    subs_dir.mkdir(parents=True, exist_ok=True)

    raw_src = str(M["raw_video"])
    vo_src = str(M["vo_audio"])
    crop = M.get("crop", "crop=1568:882:176:0")
    grade = M.get("grade", "eq=contrast=1.03:saturation=1.05")
    base_vf = f"{crop},scale=1920:1080:flags=lanczos,unsharp=5:5:0.38:5:5:0.0,fps=30"
    net_png = pathlib.Path(M.get("scanline_net") or (work / "scanline_net_8_4px.png"))
    if not net_png.exists():
        # MANDATORY 8.4px thin black scanline net — auto-generate so it can NEVER be skipped!
        import make_assets
        net_png.parent.mkdir(parents=True, exist_ok=True)
        make_assets.make_scanline_net(net_png)
    net_png = str(net_png)
    wm_png = str(M["watermark_png"])
    badge_png = str(M["coming_up_badge"])

    shot_files = []
    for idx, seg in enumerate(M["segments"]):
        sid = f"{idx:03d}_{seg['type']}"
        out_f = shots_dir / f"{sid}.mp4"
        shot_files.append(out_f)
        stype = seg["type"]

        if stype == "cold":
            dur = float(seg["e"]) - float(seg["s"])
            ass = subs_dir / f"{sid}.ass"
            write_vip_ass(ass, seg.get("captions", []))
            end_sfx = SFX_DIR / ("suspense_riser.wav" if seg.get("is_last") else "low_whoosh.wav")
            end_ms = max(0, int((dur - (1.10 if seg.get("is_last") else 0.50)) * 1000))
            run_shot([
                "ffmpeg", "-v", "error", "-y",
                "-ss", str(seg["s"]), "-t", str(dur), "-i", raw_src,
                "-i", net_png, "-i", badge_png, "-i", wm_png,
                "-i", str(SFX_DIR / "sub_impact.wav"), "-i", str(end_sfx),
                "-filter_complex", (
                    f"[0:v]{base_vf},{grade}[v0];"
                    f"[v0][1:v]overlay=0:0:format=auto[v1];"
                    f"[v1]ass='{esc_sub(ass)}'[v2];"
                    f"[v2][2:v]overlay=48:44:format=auto[v3];"
                    f"[v3][3:v]overlay=0:0:format=auto,trim=duration={dur:.3f},setpts=PTS-STARTPTS[vout];"
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=in:st=0:d=0.05,afade=t=out:st={max(0.1,dur-0.15):.3f}:d=0.15[a0];"
                    f"[4:a]volume=0.48[s1];"
                    f"[5:a]adelay={end_ms}|{end_ms},volume=0.45[s2];"
                    f"[a0][s1][s2]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS[aout]"
                ),
                "-map", "[vout]", "-map", "[aout]", *V_ENC, *COMMON_V, *COMMON_A, str(out_f)
            ], out_f, dur)

        elif stype == "date":
            dur = float(seg.get("dur", 2.5))
            run_shot([
                "ffmpeg", "-v", "error", "-y",
                "-ss", str(seg["bg_s"]), "-t", str(dur), "-i", raw_src,
                "-c:v", "libvpx-vp9", "-i", str(seg["overlay_webm"]),
                "-i", wm_png,
                "-i", str(SFX_DIR / "sub_impact.wav"), "-i", str(SFX_DIR / "camera_shutter.wav"), "-i", str(SFX_DIR / "airy_whoosh.wav"),
                "-filter_complex", (
                    f"[0:v]{base_vf},gblur=sigma=18,eq=brightness=-0.16:contrast=1.08:saturation=0.78[bg];"
                    f"[bg][1:v]overlay=0:0:format=auto:shortest=1[v1];"
                    f"[v1][2:v]overlay=0:0:format=auto,trim=duration={dur:.3f},setpts=PTS-STARTPTS[vout];"
                    f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.3f}[sil];"
                    f"[3:a]adelay=60|60,volume=0.52[s1];"
                    f"[4:a]adelay=110|110,volume=0.42[s2];"
                    f"[5:a]adelay={max(0,int((dur-0.55)*1000))}|{max(0,int((dur-0.55)*1000))},volume=0.45[s3];"
                    f"[sil][s1][s2][s3]amix=inputs=4:duration=first:normalize=0,alimiter=limit=0.92,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS[aout]"
                ),
                "-map", "[vout]", "-map", "[aout]", *V_ENC, *COMMON_V, *COMMON_A, str(out_f)
            ], out_f, dur)

        elif stype == "narration":
            dur = float(seg["vo_e"]) - float(seg["vo_s"])
            cards = seg.get("cards", [])
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(seg["bg_s"]), "-t", str(dur), "-i", raw_src]
            for c in cards:
                cmd += ["-c:v", "libvpx-vp9", "-i", str(c["webm"])]
            idx_net = 1 + len(cards)
            idx_wm = idx_net + 1
            idx_vo = idx_wm + 1
            idx_p = idx_vo + 1
            idx_m = idx_p + 1
            idx_st = idx_m + 1
            idx_w = idx_st + 1
            cmd += [
                "-i", net_png, "-i", wm_png,
                "-ss", str(seg["vo_s"]), "-t", str(dur), "-i", vo_src,
                "-i", str(SFX_DIR / "paper_slide.wav"),
                "-i", str(SFX_DIR / "marker_drag.wav"),
                "-i", str(SFX_DIR / "rubber_stamp.wav"),
                "-i", str(SFX_DIR / "low_whoosh.wav"),
            ]
            fc = [
                f"[0:v]{base_vf},{grade}[b0];",
                f"[b0][{idx_net}:v]overlay=0:0:format=auto[bnet];",
            ]
            if cards:
                en_expr = "+".join(f"between(t,{c['at']:.2f},{c['at']+c.get('dur',4.8):.2f})" for c in cards)
                fc.append("[bnet]split=2[sharp][toblur];")
                fc.append("[toblur]gblur=sigma=15,eq=brightness=-0.12:saturation=0.82[blurred];")
                fc.append(f"[sharp][blurred]overlay=0:0:enable='{en_expr}'[vcur0];")
                cur_v = "vcur0"
                for ci, c in enumerate(cards):
                    at = float(c["at"])
                    cdur = float(c.get("dur", 4.8))
                    fc.append(f"[{1+ci}:v]setpts=PTS-STARTPTS+{at:.3f}/TB[ov{ci}];")
                    nxt = f"vcur{ci+1}"
                    fc.append(f"[{cur_v}][ov{ci}]overlay=0:0:format=auto:eof_action=pass:enable='between(t,{at:.2f},{at+cdur:.2f})'[{nxt}];")
                    cur_v = nxt
            else:
                cur_v = "bnet"
            fc.append(f"[{cur_v}][{idx_wm}:v]overlay=0:0:format=auto,trim=duration={dur:.3f},setpts=PTS-STARTPTS[vout];")

            # Whisper-low Manila Foley SFX mix (volume 0.13-0.16 => ~20 dB below narrator!)
            fc.append(f"[{idx_vo}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,loudnorm=I=-14.5:TP=-1.5:LRA=8,afade=t=in:st=0:d=0.04,afade=t=out:st={max(0.1,dur-0.18):.3f}:d=0.18[vo];")
            amix_tags = ["[vo]"]
            if cards:
                n = len(cards)
                if n > 1:
                    fc.append(f"[{idx_p}:a]asplit={n}" + "".join(f"[p{i}]" for i in range(n)) + ";")
                    fc.append(f"[{idx_m}:a]asplit={n}" + "".join(f"[m{i}]" for i in range(n)) + ";")
                    fc.append(f"[{idx_st}:a]asplit={n}" + "".join(f"[st{i}]" for i in range(n)) + ";")
                else:
                    fc.append(f"[{idx_p}:a]acopy[p0];[{idx_m}:a]acopy[m0];[{idx_st}:a]acopy[st0];")
                fc.append(f"[{idx_w}:a]asplit={n+1}" + "".join(f"[w{i}]" for i in range(n + 1)) + ";")
                for i, c in enumerate(cards):
                    at = float(c["at"])
                    cdur = float(c.get("dur", 4.8))
                    d_p = int((at + 0.05) * 1000)
                    d_m = int((at + 0.65) * 1000)
                    d_s = int((at + 1.48) * 1000)
                    d_w = int((at + cdur - 0.45) * 1000)
                    fc.append(f"[p{i}]adelay={d_p}|{d_p},volume=0.15[sp{i}];")
                    fc.append(f"[m{i}]adelay={d_m}|{d_m},volume=0.13[sm{i}];")
                    fc.append(f"[st{i}]adelay={d_s}|{d_s},volume=0.16[sst{i}];")
                    fc.append(f"[w{i}]adelay={d_w}|{d_w},volume=0.15[sw{i}];")
                    amix_tags += [f"[sp{i}]", f"[sm{i}]", f"[sst{i}]", f"[sw{i}]"]
                d_end = max(0, int((dur - 0.55) * 1000))
                fc.append(f"[w{n}]adelay={d_end}|{d_end},volume=0.24[swend];")
                amix_tags.append("[swend]")
            else:
                d_end = max(0, int((dur - 0.55) * 1000))
                fc.append(f"[{idx_w}:a]adelay={d_end}|{d_end},volume=0.24[swend];")
                amix_tags.append("[swend]")

            fc.append(f"{''.join(amix_tags)}amix=inputs={len(amix_tags)}:duration=first:normalize=0,alimiter=limit=0.94,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS[aout]")
            cmd += ["-filter_complex", "".join(fc), "-map", "[vout]", "-map", "[aout]", *V_ENC, *COMMON_V, *COMMON_A, str(out_f)]
            run_shot(cmd, out_f, dur)

        elif stype == "bodycam":
            dur = float(seg["e"]) - float(seg["s"])
            ass = subs_dir / f"{sid}.ass"
            write_vip_ass(ass, seg.get("captions", []))
            run_shot([
                "ffmpeg", "-v", "error", "-y",
                "-ss", str(seg["s"]), "-t", str(dur), "-i", raw_src,
                "-i", net_png, "-i", wm_png,
                "-filter_complex", (
                    f"[0:v]{base_vf},{grade}[v0];"
                    f"[v0][1:v]overlay=0:0:format=auto[v1];"
                    f"[v1]ass='{esc_sub(ass)}'[v2];"
                    f"[v2][2:v]overlay=0:0:format=auto,trim=duration={dur:.3f},setpts=PTS-STARTPTS[vout];"
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=70,loudnorm=I=-14.5:TP=-1.5:LRA=11,afade=t=in:st=0:d=0.06,afade=t=out:st={max(0.1,dur-0.25):.3f}:d=0.25,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS[aout]"
                ),
                "-map", "[vout]", "-map", "[aout]", *V_ENC, *COMMON_V, *COMMON_A, str(out_f)
            ], out_f, dur)

    # Lossless concat + 2-pass linear -14.5 LUFS mastering
    cat_txt = work / "concat_list.txt"
    cat_txt.write_text("".join(f"file '{str(s).replace(chr(92), '/')}'\n" for s in shot_files), encoding="utf-8")
    raw_cat = work / "raw_concat.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(cat_txt), "-c", "copy", str(raw_cat)], check=True)

    p1 = subprocess.run(["ffmpeg", "-v", "info", "-i", str(raw_cat), "-af", "loudnorm=I=-14.5:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    st = json.loads(re.findall(r"\{[^{}]+\}", p1.stderr, re.S)[-1])
    ln = (
        f"loudnorm=I=-14.5:TP=-1.0:LRA=11:linear=true:"
        f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
        f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}"
    )
    final_mp4 = pathlib.Path(M["output"])
    final_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(raw_cat),
        "-c:v", "copy", "-af", ln, "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
        "-movflags", "+faststart", str(final_mp4)
    ], check=True)

    # Verify A/V drift & build Stage 3 QA sheet
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "json", str(final_mp4)], capture_output=True, text=True, check=True)
    info = json.loads(pr.stdout)["streams"]
    vd = float([x["duration"] for x in info if x["codec_type"] == "video"][0])
    ad = float([x["duration"] for x in info if x["codec_type"] == "audio"][0])
    print(f"MASTER READY: {final_mp4} | {vd/60:.2f} min | Drift={abs(vd-ad):.4f}s | {final_mp4.stat().st_size/1048576:.1f} MB")
    build_stage3_qa(final_mp4, work / "qa_stage3")


if __name__ == "__main__":
    main()
