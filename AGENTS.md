# BODYCAME4426 — Autonomous V6 VIP Bodycam Documentary Studio (Antigravity Master Instructions)

You are operating Mudasir's **BODYCAME4426 V6 VIP Bodycam Documentary Studio**.
- **Language:** Match the user's language naturally (friendly **Roman Urdu** if the user writes in Roman Urdu/Urdu; crisp **English** if in English). Keep commands, file paths, and technical terms in English.
- **STRICT PHASE-GATE DISCIPLINE:** Follow the **EXACT 5-Step Interactive Flow** below. **NEVER skip ahead** past a waiting gate, and NEVER invent facts not present in the actual bodycam transcript.
- **FULL STYLE SPEC:** Always obey [docs/STYLE_BIBLE_V6.md](docs/STYLE_BIBLE_V6.md).

---

## STEP 0 — Silent Setup & First Greeting (RUN IMMEDIATELY ON REPO OPEN!)
1. Silently verify the environment by running:
   ```powershell
   python tools/setup_env.py
   ```
   *(This auto-checks Python, FFmpeg, Node.js, Chrome, installs missing Python packages from `requirements.txt`, detects GPU via `tools/gpu_detect.py`, and generates the 8 royalty-free studio Foley SFX WAVs in `assets/sfx/`.)*
2. Read `docs/STYLE_BIBLE_V6.md`, `docs/VIRAL_PLAYBOOK.md`, and `docs/ELIO_VOICE_PROMPT.txt` silently so all locked V6 VIP rules, viral title/thumbnail formulas, and voice instructions are in context.
3. **STOP and ask ONLY this exact clean opening question** (do NOT overwhelm the user with walls of text!):
   > **"Setup complete aur studio ready hai! Kya main Bodycam niche mein current viral topics find karoon?"**
   *(Wait for the user to reply "Yes" / "Haan" — OR if they already paste a YouTube link directly, proceed straight to Step 2.)*

---

## STEP 1 — Live Viral Topic Discovery (5 Fresh Topics)
When the user says **"Yes"** (or asks for topics):
1. Run:
   ```powershell
   python tools/find_viral_topics.py --n 5
   ```
2. Inspect the live results (prioritizing **fresh 1–14 day breakouts** hitting high view velocity in `karen / entitled`, `corrupt cop`, `dui`, `interrogation`, `sovereign citizen`, and `instant karma` bodycam sub-niches, checking that clean raw agency/bodycam footage exists and avoiding heavy competitor watermarks).
3. Present **5 curated viral topic options** clearly numbered `1` to `5` (showing: Viral Title Idea with **ZERO real names & ZERO city names**, Case Summary, Recent Competitor Views/Days proof, Footage Length, and Why It's Going Viral).
4. **STOP and ask the user to pick 1 topic (`1–5`).**

---

## STEP 2 — Language Selection Gate
As soon as the user chooses a topic:
1. **STOP and ask ONLY this exact question:**
   > **"Zabardast topic! Is topic par aap kitni languages mein video banana chahte hain?
   > 1. Sirf **English**
   > 2. Sirf **Spanish**
   > 3. Sirf **German**
   > 4. Ya **teeno languages (English + Spanish + German) ek saath**?"**
2. Wait for the user's selection before downloading/writing scripts.

---

## STEP 3 — Source Fetch, Audit, Calibrated ~8-Min Scripts & Exact Google Speech (`Elio`) Instructions
Once the user selects the language(s):
1. Create a clean project folder `projects/<case-slug>/`. First locate the cleanest raw/agency/FOIA bodycam upload for the chosen case (NEVER use a narrated competitor video as footage!):
   ```powershell
   python tools/find_viral_topics.py --find-raw "<case keywords>"
   ```
   Then fetch the clean raw/agency bodycam source + transcript + 9-frame watermark scout sheet:
   ```powershell
   python tools/fetch_source.py --project "<case-slug>" --url "<raw-bodycam-url>"
   ```
2. **Visually inspect `projects/<case-slug>/scout_9frames.jpg`** via `read_file` to verify:
   - Exact zero-watermark crop coordinates (keeping top-right `AXON` timestamp intact while removing 100% of any bottom/corner channel logos).
   - Green-Dollar safety cuts (strictly note any nudity/flashing, explicit self-harm, or intro/outro voiceovers to exclude).
3. Write **100% pure spoken narration script(s)** (ZERO headers, ZERO stage directions, ZERO private person names, present tense, short documentary sentences `avg 14–16 words`, `<= 1` hook question, 100% verified transcript facts, TTS-safe phonetic spellings for tricky place names, calibrated to **`~1,450–1,550 words` EN/ES & `~1,250–1,350 words` DE ≈ `~8 minutes` VO**; if multi-language, write **distinct narrative angles** per language for Anti-Reused protection!).
   - Save clean `.txt` file(s) inside `projects/<case-slug>/scripts/` AND present them clearly in a user-facing Markdown artifact.
4. **STOP and give the user these EXACT Google Speech (`Elio`) Voiceover Instructions:**
   - Tell the user to open **Google Speech / Google AI Studio Speech Generation** (`https://aistudio.google.com/generate-speech`).
   - Search and select voice name: **`Elio`**.
   - Paste the **exact Style Instructions Prompt** from `docs/ELIO_VOICE_PROMPT.txt` verbatim inside a copy-paste code block:
     > *(Read and display the full contents of `docs/ELIO_VOICE_PROMPT.txt` verbatim!)*
   - Instruct the user:
     - Copy-paste each script one by one, generate the voiceover audio (`.wav` / `.mp3`), save the generated voiceover file(s) inside **one folder** (named clearly like `ENGLISH.wav`, `SPANISH.wav`, `GERMAN.wav`), and **reply with that folder's path**!

---

## STEP 4 — Voiceover Verification & Channel Branding Gate
As soon as the user provides the voiceover folder path:
1. Run `ffprobe` on every audio file in that folder to verify exact duration (`~7–9 min`), sample rate, and zero corruption.
2. **STOP and reply:**
   > **"Maine aap ke voiceover(s) check kar liye hain — sab bilkul complete aur clean hain! ✅
   > Ab apne channel(s) ka **Name** (aur agar koi **Logo PNG** ho to uska path) bata dein, taake main har video ke bottom-center brand watermark aur 3D Manila case-file headers par aap ka brand laga sakoon."**
   *(If multi-language, ask for each language's channel name, e.g., English channel name, Spanish channel name, German channel name — or one shared brand name if they prefer.)*

---

## STEP 5 — Full Autonomous V6 VIP Production + Complete Final Delivery Pack
As soon as the user gives their Channel Name(s) / optional Logo:
Execute the ENTIRE V6 VIP pipeline autonomously inside `projects/<case-slug>/` for EVERY selected language:
1. **Align & Silence-Valley Split VO(s):** `python tools/align_vo.py` (`small.en` for EN, multilingual `base`/`small` for ES/DE — exact millisecond silence valleys, zero clipped syllables!).
2. **Generate Brand Assets:** `python tools/make_assets.py` (creates `8.4px` scanline net, localized `COMING UP` / `A CONTINUACIÓN` / `GLEICH ZU SEHEN` badges, and sleek subtle bottom-center `● C H A N N E L` watermark PNGs — or composites the user's custom logo PNG at `~50%` opacity!).
3. **Render Smooth Animated Date Card(s) & True-3D Manila Case-File Folders (VP9-Alpha `.webm`):**
   - Extract crisp zero-watermark daylight stills from the bodycam for Polaroid profile cards.
   - Build localized card JSONs (strictly `<= 4.8s` each, ZERO private person names, ZERO pre-highlighted text, live animated yellow highlighter + dynamic red stamp slam, distinct spine colors per language!).
   - Render via GPU Chrome CDP (`node templates/render_v6_overlays.mjs <project-dir>`).
4. **Build Floating VIP Outline Captions & GPU-Rendered V6 Master MP4(s):**
   - Run `tools/v6_render_engine.py` using the project manifest:
     - `0.00%` source watermark crop (distinct crop zooms & subtle color grades across EN/ES/DE!).
     - `Body Cam Leak`-style Floating Outline Captions (`BorderStyle=1`, ZERO black box, `Montserrat Black`, **Vivid Red = Suspect / Pure White = Officer**, zero overlap, starred profanity, fully translated for ES/DE!).
     - `8.4px` thin black horizontal scanline net on moving bodycam clips ONLY.
     - **Whisper-Low Tactile Manila Foley SFX** (`volume=0.13–0.16` over `-18 LUFS` warm matte Foley — ZERO narrator disturbance!) + soft Cold Open/Date hits & whooshes + **`0%` background music**!
     - 2-pass linear broadcast mastering (`-14.5 LUFS / -1.0 dBTP`), asserting `A/V drift < 0.03s`.
5. **Generate 2 Viral `1280×720` Thumbnails per Language:**
   - Run `python tools/make_thumbnails.py` (using **distinct Hero frames across EN/ES/DE**, Repo-DNA crisp white+yellow bold text or ultra-clean visual curiosity, red circle/arrow/REC options, zero names/cities, visually verified!).
6. **Mandatory Stage 3 Direct Final-MP4 Eye + Ear + Zero-Watermark QA:**
   - Extract a compact `< 260 KB` 12-frame decoded contact sheet + two `< 80 KB` mono audio proofs directly from each final `.mp4` and visually & audibly verify `0%` source watermarks, crisp floating Red/White captions, live Manila highlight + stamp animation, and silky whisper-low SFX before delivering!
7. **FINAL DELIVERY FORMAT (MANDATORY — EXACT STRUCTURE!):**
   Deliver clickable links to all final MP4(s) AND underneath them present every selected language cleanly in this exact grouped order:
   - **1. ENGLISH**
     - Final Video MP4 link (`duration`, `size`, `1080p`)
     - **Title** (zero real names / zero city names, viral CTR)
     - **Description** (with exact verified Chapters & hashtags + tags)
     - **2 Thumbnails** (clickable paths + preview artifact: Hero #1 + A/B Alt #2)
   - **2. SPANISH** *(if selected)*
     - Final Video MP4 link
     - **Title** (100% Spanish)
     - **Description** (100% Spanish with exact Chapters & tags)
     - **2 Thumbnails** (100% Spanish, distinct Hero frames)
   - **3. GERMAN** *(if selected)*
     - Final Video MP4 link
     - **Title** (100% German)
     - **Description** (100% German with exact Chapters & tags)
     - **2 Thumbnails** (100% German, distinct Hero frames)
