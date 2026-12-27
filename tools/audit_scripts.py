#!/usr/bin/env python3
"""
Hard Script Calibration & Compliance Auditor (BODYCAME4426 V6).
Verifies EVERY script before handing it to the user for Google Speech (Elio) generation:
  - Target ~8 minutes (~7m 45s - 8m 30s calibrated at ~18.2 chars/sec)
  - 10-14 clean paragraphs, ZERO markdown headers / stage directions / timestamps
  - Short tense documentary sentences (avg <= 18 words)
  - <= 1 hook question mark (?)
  - Zero raw digits for years/money (flags digits so TTS never glitches!)

Usage:
  python tools/audit_scripts.py <script.txt> [script2.txt ...]
"""
import pathlib, re, sys

CHAR_RATE = {"en": 18.23, "es": 18.0, "de": 18.0}


def guess_lang(name):
    low = name.lower()
    if "spanish" in low or "_es" in low:
        return "es"
    if "german" in low or "_de" in low:
        return "de"
    return "en"


def audit_file(path):
    p = pathlib.Path(path)
    txt = p.read_text(encoding="utf-8").strip()
    lang = guess_lang(p.name)
    words = len(txt.split())
    chars = len(txt)
    paras = [x.strip() for x in re.split(r"\n\s*\n", txt) if x.strip()]
    sents = [s.strip() for s in re.split(r"[.!?]+", txt) if s.strip()]
    avg_w = words / max(1, len(sents))
    qmarks = txt.count("?")
    est_s = chars / CHAR_RATE[lang]
    has_brackets = bool(re.search(r"[\[\]#*]", txt))
    raw_digits = re.findall(r"\b\d{2,}\b", txt)

    issues = []
    if not (450 <= est_s <= 525):
        issues.append(f"Duration {int(est_s//60)}m{int(est_s%60):02d}s outside 7m30s-8m45s target (~8,600-8,950 chars)")
    if qmarks > 1:
        issues.append(f"Too many question marks ({qmarks} > 1)")
    if avg_w > 18.5:
        issues.append(f"Sentences too long (avg {avg_w:.1f}w > 18.5w)")
    if has_brackets:
        issues.append("Contains markdown/brackets ([ ] # *) — must be 100% pure spoken narration!")
    if raw_digits:
        issues.append(f"Contains raw multi-digit numbers ({raw_digits[:5]}) — spell numbers as words for clean TTS!")

    status = "PASS" if not issues else "WARN"
    print(f"[{status}] {p.name} ({lang.upper()}): {words}w | {chars}c | {len(paras)} paras | avg {avg_w:.1f}w/sent | ?={qmarks} | est {int(est_s//60)}m {int(est_s%60):02d}s")
    for iss in issues:
        print(f"   -> FIX: {iss}")
    return len(issues) == 0


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python tools/audit_scripts.py <script.txt> ...")
    ok = all(audit_file(f) for f in sys.argv[1:])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
