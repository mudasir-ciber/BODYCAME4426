#!/usr/bin/env python3
"""
Step 1 & Step 3 Live YouTube Viral Bodycam Scanner + Clean Raw/Agency Source Finder.

Modes:
  1. Find 5 fresh recent viral breakouts (last 7-30 days, high view velocity):
       python tools/find_viral_topics.py --n 5
  2. Find clean raw / official police agency / FOIA footage for a chosen case:
       python tools/find_viral_topics.py --find-raw "maumee ohio grandmother little league bodycam"

Zero static CSVs or license locks required — pulls 100% live fresh YouTube data via yt-dlp!
"""
import argparse, json, subprocess, sys, urllib.parse

# YouTube official search filter tokens:
# EgIIAw%3D%3D = Uploaded This Week | EgIIBA%3D%3D = Uploaded This Month
SP_WEEK = "EgIIAw%253D%253D"
SP_MONTH = "EgIIBA%253D%253D"

VIRAL_QUERIES = [
    ("entitled", "entitled woman arrested bodycam"),
    ("entitled", "karen arrested bodycam"),
    ("cop",      "corrupt cop arrested bodycam"),
    ("dui",      "drunk cop pulled over bodycam"),
    ("karma",    "bodycam instant karma arrest"),
    ("interrog", "police interrogation caught lying bodycam"),
]

AGENCY_HINTS = (
    "police", "sheriff", "patrol", "department", "foia", "raw", "full",
    "official", "county", "court", "city of", "real body cams", "bodycam",
)


def yt_flat_search(url_or_query, max_items=12):
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-4", "--no-warnings", "--flat-playlist",
        "--playlist-end", str(max_items),
        "--dump-json", url_or_query,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        vid = d.get("id")
        if not vid or len(vid) != 11:
            continue
        out.append({
            "id": vid,
            "title": d.get("title") or "",
            "channel": d.get("channel") or d.get("uploader") or "",
            "views": int(d.get("view_count") or 0),
            "duration_s": int(d.get("duration") or 0),
            "duration_min": round((d.get("duration") or 0) / 60.0, 1),
            "url": f"https://www.youtube.com/watch?v={vid}",
        })
    return out


def find_viral_breakouts(n=5, window="week"):
    sp = SP_WEEK if window == "week" else SP_MONTH
    seen = set()
    pool = []
    for sub, q in VIRAL_QUERIES:
        enc = urllib.parse.quote_plus(q)
        search_url = f"https://www.youtube.com/results?search_query={enc}&sp={sp}"
        for it in yt_flat_search(search_url, max_items=10):
            if it["id"] in seen:
                continue
            # Filter for real long-form bodycam videos (8-70 min) with strong breakout views
            if it["duration_s"] < 480 or it["duration_s"] > 4200:
                continue
            if it["views"] < (20000 if window == "week" else 40000):
                continue
            seen.add(it["id"])
            it["sub_niche"] = sub
            it["window"] = window
            pool.append(it)

    # Fallback to monthly window if weekly returned fewer than n strong breakouts
    if len(pool) < n and window == "week":
        more = find_viral_breakouts(n=n, window="month")
        for it in more:
            if it["id"] not in seen:
                seen.add(it["id"])
                pool.append(it)

    pool.sort(key=lambda x: x["views"], reverse=True)
    return pool[: max(n, 8)]


def find_raw_sources(case_query, n=8):
    queries = [
        f"{case_query} full bodycam",
        f"{case_query} raw bodycam footage",
        f"{case_query} police department bodycam",
    ]
    seen = set()
    pool = []
    for q in queries:
        for it in yt_flat_search(f"ytsearch8:{q}", max_items=8):
            if it["id"] in seen or it["duration_s"] < 300:
                continue
            seen.add(it["id"])
            ch_low = (it["channel"] + " " + it["title"]).lower()
            score = 0
            if any(k in ch_low for k in ("police department", "sheriff", "state patrol", "city of", "county")):
                score += 50
            if any(k in ch_low for k in ("raw", "full", "unedited", "foia", "bodycam")):
                score += 20
            if any(k in ch_low for k in ("reaction", "reacts", "breakdown", "lawyer reacts", "podcast")):
                score -= 60
            score += min(30, it["duration_s"] // 60)
            it["raw_score"] = score
            pool.append(it)
    pool.sort(key=lambda x: (x["raw_score"], x["duration_s"]), reverse=True)
    return pool[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--window", choices=["week", "month"], default="week")
    ap.add_argument("--find-raw", default=None, help="Search clean raw/agency footage for a chosen case")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.find_raw:
        res = find_raw_sources(a.find_raw, n=max(a.n, 6))
        if a.json:
            print(json.dumps(res, indent=2))
            return
        print(f"=== Clean Raw / Agency Source Candidates for: {a.find_raw} ===")
        for i, it in enumerate(res, 1):
            print(f"{i}. [score={it['raw_score']}] {it['title']}")
            print(f"   Channel: {it['channel']} | Length: {it['duration_min']} min | Views: {it['views']:,}")
            print(f"   URL: {it['url']}")
        return

    res = find_viral_breakouts(n=a.n, window=a.window)
    if a.json:
        print(json.dumps(res[: a.n], indent=2))
        return

    print(f"=== Top {min(a.n, len(res))} Fresh Viral Bodycam Breakouts (Live YouTube) ===")
    for i, it in enumerate(res[: a.n], 1):
        print(f"{i}. [{it['sub_niche'].upper()} | {it['window']}] {it['title']}")
        print(f"   Views: {it['views']:,} | Length: {it['duration_min']} min | Channel: {it['channel']}")
        print(f"   URL: {it['url']}")


if __name__ == "__main__":
    main()
