#!/usr/bin/env python3
"""
Step 1 Live Viral Bodycam Topic Finder.
Searches YouTube for fresh high-velocity bodycam uploads (entitled, corrupt cop, DUI,
instant karma, interrogation) and ranks candidates by views-per-day velocity.

Usage:
  python tools/find_viral_topics.py --n 5 [--days 21]
"""
import argparse, datetime, json, subprocess, sys

QUERIES = [
    "bodycam entitled woman arrested",
    "corrupt cop arrested bodycam",
    "drunk cop pulled over bodycam",
    "bodycam instant karma arrest",
    "bodycam refuses to leave arrested",
]


def search_query(query, count=8):
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-4", "--no-warnings", "--flat-playlist", "--dump-json",
        f"ytsearch{count}:{query}"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    items = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        dur = d.get("duration") or 0
        views = d.get("view_count") or 0
        if dur < 480 or dur > 4200 or views < 15000:
            continue
        items.append({
            "id": d.get("id"),
            "title": d.get("title", ""),
            "channel": d.get("channel") or d.get("uploader") or "",
            "views": views,
            "duration_min": round(dur / 60.0, 1),
            "url": f"https://www.youtube.com/watch?v={d.get('id')}",
            "query": query,
        })
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    seen = set()
    pool = []
    for q in QUERIES:
        for it in search_query(q, count=8):
            if it["id"] and it["id"] not in seen:
                seen.add(it["id"])
                pool.append(it)

    pool.sort(key=lambda x: x["views"], reverse=True)
    top = pool[: max(a.n * 2, 10)]

    if a.json:
        print(json.dumps(top[: a.n], indent=2))
        return

    print(f"=== Top Viral Bodycam Candidates ({len(top)} scanned) ===")
    for i, it in enumerate(top[: a.n], 1):
        print(f"{i}. {it['title']}")
        print(f"   Views: {it['views']:,} | Length: {it['duration_min']} min | Channel: {it['channel']}")
        print(f"   URL: {it['url']}")


if __name__ == "__main__":
    main()
