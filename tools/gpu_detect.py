#!/usr/bin/env python3
"""
Standalone GPU Video Encoder Auto-Detector (NVENC > AMF > QSV > VideoToolbox > CPU libx264).
Tests a 1-second encode against FFmpeg and caches gpu_profile.json in the repo root.
"""
import json, os, pathlib, platform, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE_FILE = ROOT / "gpu_profile.json"

CANDIDATES = [
    ("h264_nvenc", ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "18", "-pix_fmt", "yuv420p"]),
    ("h264_amf",   ["-c:v", "h264_amf", "-quality", "quality", "-rc", "cqp", "-qp_i", "18", "-qp_p", "18", "-pix_fmt", "yuv420p"]),
    ("h264_qsv",   ["-c:v", "h264_qsv", "-preset", "veryslow", "-global_quality", "16", "-pix_fmt", "nv12"]),
    ("h264_videotoolbox", ["-c:v", "h264_videotoolbox", "-q:v", "68", "-pix_fmt", "yuv420p"]),
]
CPU_FALLBACK = ("libx264", ["-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p"])


def _probe_encoder(name, args):
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", "color=c=black:s=640x360:d=0.4:r=30",
        *args, "-f", "null", "-"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0


def get_profile(force=False):
    if CACHE_FILE.exists() and not force:
        try:
            data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            if "ffmpeg_video_args" in data:
                return data
        except Exception:
            pass

    chosen_name, chosen_args = CPU_FALLBACK
    for name, args in CANDIDATES:
        if name == "h264_videotoolbox" and platform.system() != "Darwin":
            continue
        if _probe_encoder(name, args):
            chosen_name, chosen_args = name, args
            break

    prof = {
        "os": platform.system(),
        "encoder": chosen_name,
        "ffmpeg_video_args": chosen_args,
    }
    CACHE_FILE.write_text(json.dumps(prof, indent=2), encoding="utf-8")
    return prof


if __name__ == "__main__":
    p = get_profile(force=("--force" in sys.argv))
    print(f"GPU Profile Ready: {p['encoder']} -> {' '.join(p['ffmpeg_video_args'])}")
