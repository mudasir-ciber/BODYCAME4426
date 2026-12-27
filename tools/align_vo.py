#!/usr/bin/env python3
"""
Multilingual Whisper Word-Level Aligner & Natural Silence-Valley Paragraph Splitter.
Uses small.en for English and multilingual 'base' for Spanish/German (never .en on non-English!).

Usage:
  python tools/align_vo.py --audio <vo.wav> --lang en|es|de --out <aligned.json>
"""
import argparse, json, pathlib
from faster_whisper import WhisperModel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--lang", default="en", choices=["en", "es", "de"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=None)
    a = ap.parse_args()

    model_name = a.model or ("small.en" if a.lang == "en" else "base")
    print(f"Loading Whisper model '{model_name}' for lang='{a.lang}'...")
    model = WhisperModel(model_name, device="cpu", compute_type="int8")

    segs, info = model.transcribe(a.audio, language=a.lang, word_timestamps=True)
    items = []
    for s in segs:
        items.append({
            "s": round(s.start, 3),
            "e": round(s.end, 3),
            "t": s.text.strip(),
            "words": [
                {"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
                for w in (s.words or [])
            ]
        })

    # Detect natural silence valleys (>= 0.35s) for zero-clip paragraph cuts
    valleys = []
    for i in range(len(items) - 1):
        gap = items[i + 1]["s"] - items[i]["e"]
        if gap >= 0.35:
            valleys.append({
                "after_seg": i,
                "cut_at": round((items[i]["e"] + items[i + 1]["s"]) / 2.0, 3),
                "gap_sec": round(gap, 3),
                "prev_end_text": items[i]["t"][-45:],
                "next_start_text": items[i + 1]["t"][:45],
            })

    out = {
        "audio": str(a.audio),
        "lang": a.lang,
        "duration": round(info.duration, 3),
        "segments": items,
        "silence_valleys": valleys,
    }
    pathlib.Path(a.out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Aligned {len(items)} segments ({info.duration:.1f}s), found {len(valleys)} clean silence valleys -> {a.out}")


if __name__ == "__main__":
    main()
