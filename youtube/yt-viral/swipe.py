#!/usr/bin/env python3
"""swipe.py - rank collected videos by how far each beat its OWN channel, then name the formula.

    python3 swipe.py collected.json
    python3 swipe.py channel1.json channel2.json --min 2.0 --json

Input is one or more files. Each can be a list you collected - one object per video:

    [{"channel":"Some Channel","title":"...","views":412000,"url":"...","duration":613}, ...]

or yt-dlp's own output, read as it is: `yt-dlp --flat-playlist -J <channel>/videos` (one JSON
document with "entries") or `yt-dlp -j ...` (one video per line). "view_count" is read as views,
and a video's channel falls back to the playlist's channel. Entries with no view count (upcoming
premieres, live streams, tabs yt-dlp did not expand) are skipped and counted. Shorts (a /shorts/
URL) get their own median, "Channel (Shorts)", because their views are not comparable with the
same channel's long videos.

Raw view counts rank channel size, not ideas. A 400k video on a 2M-subscriber channel is a normal
Tuesday; a 400k video on a channel whose median is 30k is the thing worth studying. So every video
is scored as a MULTIPLE OF ITS OWN CHANNEL'S MEDIAN, which needs at least four videos per channel
to mean anything - the tool says so rather than quietly ranking on noise.

The formula comes from ../yt-script/hooks.json, matched against the TITLE. It is a judgement
about the words on screen, not a claim about why the video worked.
"""
import json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FORMULAS = json.load(open(os.path.join(HERE, "..", "yt-script", "hooks.json"), encoding="utf-8"))["hooks"]

def video(d, channel):
    url = d.get("url") or d.get("webpage_url") or ""
    if not url.startswith("http") and d.get("id"):
        url = f"https://www.youtube.com/watch?v={d['id']}"
    ch = d.get("channel") or d.get("uploader") or channel or "?"
    if "/shorts/" in url: ch += " (Shorts)"
    return {"channel": ch, "title": d.get("title") or "", "url": url, "duration": d.get("duration"),
            "views": d["views"] if "views" in d else d.get("view_count")}

def flatten(d, channel=None):
    if isinstance(d, list):
        return [r for x in d for r in flatten(x, channel)]
    if not isinstance(d, dict):
        return []
    if isinstance(d.get("videos"), list):                 # {"videos": [...]}
        return flatten(d["videos"], channel)
    if isinstance(d.get("entries"), list):                # a yt-dlp playlist, channel or channel tab
        return flatten(d["entries"], d.get("channel") or d.get("uploader") or channel)
    return [video(d, channel)]

def load_rows(path):
    raw = open(path, encoding="utf-8-sig").read()
    try:
        docs = [json.loads(raw)]
    except json.JSONDecodeError:                          # yt-dlp -j: one JSON object per line
        docs = [json.loads(l) for l in raw.splitlines() if l.strip()]
    return flatten(docs)

def classify(title):
    scored = []
    for f in FORMULAS:
        n = sum(1 for p in f["match"] if re.search(p, title, re.I))
        if n: scored.append((n, f["name"]))
    scored.sort(reverse=True)
    return scored[0][1] if scored else "Unclassified"

def main():
    if hasattr(sys.stdout, "reconfigure"):   # Windows pipes default to cp1252, which cannot print ₹ or emoji
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    lo = float(a[a.index("--min") + 1]) if "--min" in a else 1.5
    files = [x for x in a if not x.startswith("--") and not re.match(r"^[\d.]+$", x)]
    if not files or not all(os.path.exists(f) for f in files): print(__doc__); sys.exit(1)
    rows = [r for f in files for r in load_rows(f)]
    no_views = sum(1 for r in rows if r["views"] is None)
    rows = [r for r in rows if r["views"] is not None]
    by = {}
    for r in rows: by.setdefault(r["channel"], []).append(r)
    out, thin = [], []
    for ch, vids in by.items():
        views = [float(v["views"]) for v in vids]
        med = statistics.median(views) if views else 0
        if len(vids) < 4:
            thin.append((ch, len(vids)))
            continue
        for v in vids:
            m = (float(v["views"]) / med) if med else 0
            out.append({"channel": ch, "title": v["title"], "views": int(v["views"]),
                        "median": int(med), "multiple": round(m, 2),
                        "formula": classify(v["title"]), "url": v["url"]})
    out = [r for r in out if r["multiple"] >= lo]
    out.sort(key=lambda r: -r["multiple"])
    if as_json:
        print(json.dumps({"outliers": out, "skipped_thin_channels": thin,
                          "skipped_no_view_count": no_views}, indent=1)); return
    print(f"\n  {len(rows)} videos across {len(by)} channels, outliers at {lo}x or better\n")
    if no_views:
        print(f"    skipped {no_views} entries with no view count (upcoming, live, or an unexpanded tab)\n")
    for r in out[:25]:
        print(f"    {r['multiple']:5.2f}x  {r['views']:>9,}  vs {r['median']:>9,} median   {r['channel'][:22]:<22} {r['title'][:52]}")
        print(f"            {r['formula']}")
    if not out: print("    nothing cleared the threshold - collect more per channel or lower --min")
    if thin:
        print(f"\n  skipped {len(thin)} channel(s) with under 4 videos collected - a median off one or")
        print( "  two videos is not a median: " + ", ".join(f"{c} ({n})" for c, n in thin[:6]))
    counts = {}
    for r in out: counts[r["formula"]] = counts.get(r["formula"], 0) + 1
    if counts:
        print("\n  formulas among the outliers")
        for f, n in sorted(counts.items(), key=lambda x: -x[1]):
            print(f"    {n:2d}x  {f}")
    print()

if __name__ == "__main__":
    main()
