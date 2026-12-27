#!/usr/bin/env python3
"""
Synthesizes 8 crisp, 100% original royalty-free Studio Foley SFX WAVs into assets/sfx/
tuned to the exact V6 VIP warm-matte profile (-18 LUFS base, ready for whisper-low 0.13-0.16 Manila mix!).
Zero copyrighted third-party audio files needed.
"""
import pathlib, subprocess, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SFX_DIR = ROOT / "assets" / "sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000


def write_wav_raw(path, samples):
    samples = np.clip(samples, -0.98, 0.98)
    pcm = (samples * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        if pcm.ndim == 1:
            stereo = np.column_stack([pcm, pcm]).ravel()
        else:
            stereo = pcm.ravel()
        wf.writeframes(stereo.tobytes())


def smooth_env(n, atk_s, rel_s):
    e = np.ones(n, dtype=np.float64)
    a = min(n, int(atk_s * SR))
    r = min(n, int(rel_s * SR))
    if a > 0:
        e[:a] = np.linspace(0, 1, a) ** 1.5
    if r > 0:
        e[-r:] *= np.linspace(1, 0, r) ** 1.8
    return e


def master_sfx(raw_wav, final_wav, eq_filter, target_lufs=-18.0):
    af = f"{eq_filter},loudnorm=I={target_lufs}:TP=-2.0:LRA=7"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(raw_wav),
        "-af", af, "-ar", "48000", "-ac", "2", str(final_wav)
    ], check=True)
    raw_wav.unlink(missing_ok=True)


def build_all():
    rng = np.random.default_rng(4426)

    # 1. paper_slide.wav (0.75s tactile Manila folder glide)
    t = np.linspace(0, 0.75, int(0.75 * SR), endpoint=False)
    noise = rng.normal(0, 1, len(t))
    # Subtle paper texture flutter envelope
    env = np.sin(np.pi * t / 0.75) ** 1.4 * (0.75 + 0.25 * np.sin(2 * np.pi * 11 * t))
    sig = noise * env * 0.45
    raw = SFX_DIR / "_raw_paper.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "paper_slide.wav", "highpass=f=380,lowpass=f=3200,equalizer=f=1400:t=q:w=1.2:g=4", -18.0)

    # 2. marker_drag.wav (0.70s felt-tip highlighter sweep)
    t = np.linspace(0, 0.70, int(0.70 * SR), endpoint=False)
    noise = rng.normal(0, 1, len(t))
    # Subtle rising friction pitch of felt tip on paper
    grain = np.sin(2 * np.pi * (900 + 500 * t) * t) * 0.14
    env = smooth_env(len(t), 0.04, 0.18) * (0.85 + 0.15 * np.sin(2 * np.pi * 18 * t))
    sig = (noise * 0.55 + grain) * env
    raw = SFX_DIR / "_raw_marker.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "marker_drag.wav", "highpass=f=650,lowpass=f=3600,equalizer=f=1850:t=q:w=1.5:g=5", -18.0)

    # 3. rubber_stamp.wav (0.45s wooden desk rubber stamp thud)
    t = np.linspace(0, 0.45, int(0.45 * SR), endpoint=False)
    thump = np.sin(2 * np.pi * (145 * np.exp(-t * 14) + 52) * t) * np.exp(-t * 18)
    wood_click = rng.normal(0, 1, len(t)) * np.exp(-t * 65) * 0.55
    sig = thump * 0.90 + wood_click
    raw = SFX_DIR / "_raw_stamp.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "rubber_stamp.wav", "highpass=f=45,lowpass=f=2400", -18.0)

    # 4. low_whoosh.wav (0.60s smooth warm matte cut whoosh)
    t = np.linspace(0, 0.60, int(0.60 * SR), endpoint=False)
    noise = rng.normal(0, 1, len(t))
    sub = np.sin(2 * np.pi * (95 - 45 * (t / 0.60)) * t) * 0.35
    env = np.sin(np.pi * (t / 0.60) ** 0.85) ** 1.8
    sig = (noise * 0.6 + sub) * env
    raw = SFX_DIR / "_raw_whoosh.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "low_whoosh.wav", "highpass=f=55,lowpass=f=2200", -18.0)

    # 5. airy_whoosh.wav (0.65s soft date exit breath)
    t = np.linspace(0, 0.65, int(0.65 * SR), endpoint=False)
    noise = rng.normal(0, 1, len(t))
    env = np.sin(np.pi * t / 0.65) ** 2.0
    sig = noise * env * 0.5
    raw = SFX_DIR / "_raw_airy.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "airy_whoosh.wav", "highpass=f=140,lowpass=f=3200", -18.0)

    # 6. sub_impact.wav (0.85s cinematic documentary sub-thud)
    t = np.linspace(0, 0.85, int(0.85 * SR), endpoint=False)
    freq = 120 * np.exp(-t * 7.5) + 38
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 4.8)
    punch = rng.normal(0, 1, len(t)) * np.exp(-t * 42) * 0.45
    sig = sub * 0.85 + punch
    raw = SFX_DIR / "_raw_impact.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "sub_impact.wav", "highpass=f=35,lowpass=f=2400", -17.0)

    # 7. camera_shutter.wav (0.35s crisp DSLR mechanical double-click)
    t = np.linspace(0, 0.35, int(0.35 * SR), endpoint=False)
    c1 = rng.normal(0, 1, len(t)) * np.exp(-((t - 0.015) / 0.008) ** 2) * (t >= 0.005)
    c2 = rng.normal(0, 1, len(t)) * np.exp(-((t - 0.075) / 0.010) ** 2) * (t >= 0.060) * 0.75
    sig = (c1 + c2) * 0.8
    raw = SFX_DIR / "_raw_shutter.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "camera_shutter.wav", "highpass=f=280,lowpass=f=4200", -18.0)

    # 8. suspense_riser.wav (1.15s smooth tension swell into Date Reveal)
    t = np.linspace(0, 1.15, int(1.15 * SR), endpoint=False)
    p = t / 1.15
    noise = rng.normal(0, 1, len(t))
    tone = np.sin(2 * np.pi * np.cumsum(70 + 180 * (p ** 2)) / SR) * 0.35
    env = (p ** 2.4) * smooth_env(len(t), 0.05, 0.04)
    sig = (noise * 0.5 + tone) * env
    raw = SFX_DIR / "_raw_riser.wav"
    write_wav_raw(raw, sig)
    master_sfx(raw, SFX_DIR / "suspense_riser.wav", "highpass=f=60,lowpass=f=3200", -18.0)

    print(f"Generated 8 royalty-free Studio Foley SFX WAVs in {SFX_DIR}")


if __name__ == "__main__":
    build_all()
