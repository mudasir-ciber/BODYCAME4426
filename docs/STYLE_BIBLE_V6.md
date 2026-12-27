# BODYCAME4426 — Locked V6 VIP Bodycam Documentary Style Bible

Every video produced by this studio follows these non-negotiable visual, audio, pacing, privacy, and anti-reused rules.

---

## 1. Visual Language & Locked V6 VIP Look
- **Resolution & Frame Rate:** `1920x1080` (`16:9`), `30 fps`, GPU-accelerated (`h264_nvenc` / `h264_amf` / `h264_qsv` / `libx264` fallback), `High@4.1`, timescale `15360`, lossless shot concat.
- **Zero Source Channel Watermarks (`0.00%` Tolerance):**
  - Inspect a 9-frame scout sheet of EVERY downloaded bodycam source BEFORE editing (`tools/fetch_source.py`).
  - Crop cleanly (top-anchored 16:9 crop preserving authentic top-right `AXON BODY 4` timestamp) to eliminate 100% of third-party channel corner badges, subscribe bars, and intro/outro voiceovers.
  - NEVER use another competitor's narrated/captioned video as footage — use clean agency/court/raw bodycam releases only.
- **Floating VIP Outline Captions (ZERO Black Box!):**
  - `Montserrat Black`, `Fontsize=58`, `BorderStyle=1` (`Outline=4.8`, `Shadow=2.6`, `MarginV=94`), ALL-CAPS, 2–5 words per beat, strict zero-overlap (`end <= next_start - 0.04s`), starred profanity (`F******`, `S***`).
  - **Police Officers / Dispatch / Judge / Witnesses:** Crisp Pure **WHITE (`#FFFFFF` / ASS `&H00FFFFFF`)**
  - **Suspect / 911 Caller:** Bright Vivid **RED (`#FF3B30` / ASS `&H00303BFF`)**
- **Subtle Bottom-Center Channel Watermark (`Y=1028`, `~48%` opacity):**
  - Translucent crimson record dot `●` + wide-tracked uppercase channel name (or custom logo PNG if supplied by user) positioned cleanly beneath the floating captions (`tools/make_assets.py`).
- **`8.4px` Thin Horizontal Scanline Net (`12%` opacity):**
  - Applied ONLY on moving real bodycam video clips (`0%` on True-3D Manila Case-File Folders and Date reveals) for subtle documentary texture & copyright shield.
- **Soft Feathered Privacy Blurs:**
  - Blur unblurred children's faces, bystanders, license plates, home addresses, and cruiser MDT screens cleanly if not already redacted by the police department.

---

## 2. True-3D Manila Case-File Folders & Smooth Animated Dates
- **Smooth Animated Documentary Date Cards (`templates/v6_date_reveal.html` → VP9-Alpha `.webm`, `2.5s`):**
  - Glowing crimson date (`#ff3b30` + crisp dark stroke), expanding gradient accent rule, and crisp white location/time subtitle over darkened blurred live bodycam (`gblur=sigma=18`).
- **True-3D Manila Case-File Folders (`templates/v6_3d_manila_folder.html` → VP9-Alpha `.webm`, `4.8s` MAX):**
  - Rendered via GPU Headless Chrome CDP (`templates/render_v6_overlays.mjs`) with 3D perspective glide-in, gentle floating hover, and smooth 3D exit.
  - Branded with the user's Channel Name, custom agency seal, crisp paper-clipped daylight photo (for Suspect/Evidence profile cards), and essential 3–4 readable lines ONLY (zero clutter, zero overflow).
  - **ZERO Pre-Highlighted Text:** Text enters 100% clean; at `t = 0.65s -> 1.35s` the translucent yellow highlighter sweeps LIVE left-to-right (`0% -> 100%`), followed at `t = 1.48s` by a dynamic Red Rubber Stamp Slam (`DETAINED`, `ARRESTED`, `HIGH RISK`, `GUILTY`, etc.).
  - **Card Pacing:** Strictly `<= 5.0s` each, displayed ONLY during the exact matching narration beat over darkened blurred bodycam; NEVER stack 2 cards back-to-back.

---

## 3. Audio & Whisper-Low Foley SFX Mandate (`0%` Music!)
- **`0%` Background Music** across the entire video (Cold Open, Dates, Narration, and Live Bodycam — NEVER add music).
- **Original Bodycam Audio NEVER Muted** during live footage scenes (`-14.5 LUFS` balanced with narrator VO).
- **Whisper-Low Tactile Manila Foley SFX (`~20 dB` below VO — ZERO Narrator Disturbance!):**
  - Every Manila Foley SFX (`paper_slide`, `marker_drag`, `rubber_stamp`, `low_whoosh`) is base-normalized to `-18 LUFS` with warm matte lowpass (`2600–3600 Hz`) and mixed at `volume = 0.13–0.16` over `-14.5 LUFS` narration:
    - `t + 0.05s`: Paper envelope slide (`volume=0.15`)
    - `t + 0.65s`: Felt-tip marker drag synced to live yellow highlighter (`volume=0.13`)
    - `t + 1.48s`: Wooden rubber stamp thud synced to stamp slam (`volume=0.16`)
    - `t + 4.35s`: Soft low exit whoosh (`volume=0.15`)
  - Cold Open cuts use clean soft cinematic sub-hits (`volume=0.45`) & short low whooshes (`volume=0.42`), peaking via a gentle suspense riser into the Date Reveal (sub-hit + DSLR shutter + airy exit whoosh).
- **Broadcast Mastering:** 2-pass linear `loudnorm=I=-14.5:TP=-1.0:LRA=11`, A/V sync drift `< 0.03s`.

---

## 4. Scripting, Privacy, Green-Dollar & Multi-Language Anti-Reused Rules
- **Pacing & Ratio:**
  - `00:00–00:30` Explosive Cold Open highlights (`● COMING UP` / `● A CONTINUACIÓN` / `● GLEICH ZU SEHEN`).
  - First 10 minutes: lean high-retention pacing (`~20%` narration / `~80%` real footage).
  - Full video (`20–30 min`): `~25–32%` narration (`~1,450–1,550 words` ≈ `~8 min` VO) + `~68–75%` live bodycam.
- **Strict Privacy & Factuality:**
  - **ZERO private person names** (especially minors/bystanders!) in scripts or Manila cards — use roles (`the suspect`, `her daughter`, `her son-in-law`, `the officer`).
  - **Present tense**, calm & tense true-crime documentary tone, short punchy sentences (`avg 14–16 words`), **≤ 1 hook question**, 100% strictly verified from transcript (ZERO invented facts).
  - **TTS-Safe Pronunciations:** Spell tricky local place names phonetically for each language's TTS (e.g., `Maumee` → `Maw-mee` EN / `Maumi` ES / `Mohmie` DE) and write dates/numbers as spoken words.
- **Green-Dollar Safety:** Automatically exclude flashing/nudity, graphic gore, explicit self-harm dialogue, and slurs.
- **Multi-Language Anti-Reused Shield (`EN` / `ES` / `DE`):**
  - Distinct narrative angles (EN: Chronological Escalation | ES: Two-Versions Contrast | DE: Reverse-Mystery Police Procedure).
  - Distinct zoom crops (`1568×882` / `1536×864` / `1504×846`), subtle color grades, distinct Cold Open clip orders, distinct Manila spine colors (Blue / Crimson / Slate), and 100% localized dates, badges, captions, Manila folders, watermarks, and **2 distinct `1280×720` Thumbnails per language** (different Hero frames across languages!).
