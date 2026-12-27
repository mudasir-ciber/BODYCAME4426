#!/usr/bin/env python3
"""
Step 0 Environment Setup & Health Check for BODYCAME4426 V6 VIP Studio.
Silently checks FFmpeg, Node.js, Chrome, installs missing Python deps, detects GPU,
and builds the 8 royalty-free Studio Foley SFX WAVs if not already present.
"""
import importlib.util, os, pathlib, platform, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def check_bin(name, alt=None):
    return shutil.which(name) or (shutil.which(alt) if alt else None)


def find_chrome():
    cands = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
    ]
    return next((p for p in cands if os.path.exists(p)), None)


def main():
    print("=== BODYCAME4426 V6 VIP Studio — Environment Setup ===")
    missing_sys = []
    for tool in ("ffmpeg", "ffprobe", "node"):
        found = check_bin(tool)
        print(f"  [{'OK' if found else 'MISSING'}] {tool}: {found or 'NOT FOUND'}")
        if not found:
            missing_sys.append(tool)

    chrome = find_chrome()
    print(f"  [{'OK' if chrome else 'MISSING'}] Chrome/Edge: {chrome or 'NOT FOUND'}")
    if not chrome:
        missing_sys.append("Google Chrome / Edge")

    # Check & install Python dependencies
    pkgs = [("yt_dlp", "yt-dlp"), ("faster_whisper", "faster-whisper"), ("PIL", "Pillow"), ("numpy", "numpy")]
    need_pip = [pip_name for mod, pip_name in pkgs if importlib.util.find_spec(mod) is None]
    if need_pip:
        print(f"  [INSTALLING] Python packages: {', '.join(need_pip)}")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", *need_pip], check=True)
    else:
        print("  [OK] Python packages: yt-dlp, faster-whisper, Pillow, numpy")

    if missing_sys:
        print("\nWARNING: Missing system tools:", ", ".join(missing_sys))
        if platform.system() == "Windows":
            print("Install via winget: winget install Gyan.FFmpeg OpenJS.NodeJS.LTS Google.Chrome")
        elif platform.system() == "Darwin":
            print("Install via brew: brew install ffmpeg node && brew install --cask google-chrome")
        sys.exit(1)

    # Detect GPU profile
    sys.path.insert(0, str(ROOT / "tools"))
    import gpu_detect
    prof = gpu_detect.get_profile()
    print(f"  [OK] GPU Encoder: {prof['encoder']}")

    # Generate 8 royalty-free Studio Foley SFX WAVs if missing
    sfx_dir = ROOT / "assets" / "sfx"
    needed_sfx = ["paper_slide.wav", "marker_drag.wav", "rubber_stamp.wav", "low_whoosh.wav",
                  "airy_whoosh.wav", "sub_impact.wav", "camera_shutter.wav", "suspense_riser.wav"]
    if not all((sfx_dir / f).exists() for f in needed_sfx):
        print("  [BUILDING] Synthesizing 8 royalty-free Studio Foley SFX WAVs...")
        import generate_sfx
        generate_sfx.build_all()
    else:
        print("  [OK] Studio Foley SFX Vault: 8/8 ready")

    print("\nSTUDIO READY ✅")


if __name__ == "__main__":
    main()
