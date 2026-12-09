#!/usr/bin/env python3
"""retention.py - read a YouTube Studio audience-retention export and find the leaks.

    python3 retention.py retention.csv --duration 300
    python3 retention.py retention.csv --duration 300 --transcript transcript.srt   # what was said at each drop
    python3 retention.py retention.csv --duration 300 --json

Get the file from Studio: Analytics -> a video -> Engagement -> the audience-retention chart ->
the download icon -> "Audience retention". Two columns, a position (percent or seconds) and a
percentage still watching. --duration is the video's length in seconds; pass it whenever the
position column is a percentage.

This is for LONG-FORM YouTube videos. Our YouTube is long-form only; short-form goes on Instagram
and is judged there (average watch time, sends per reach - see review.md). A video under 60
seconds is refused rather than given long-form advice: a 30-second "opening" is half of it.

It reports three things, because they are three different problems with three different fixes:
  HOOK LEAK    what you lost in the first 30 seconds
  CLIFFS       single steep drops - a specific moment people left at
  SLIDE        the steady bleed rate across the middle, cliffs left out

With --transcript it prints what you were saying at each cliff, which is the only version of this
report you can act on without scrubbing the video yourself.
"""
import csv, json, os, re, sys

LONG_MIN = 60.0   # seconds; anything shorter is short-form, which we publish on Instagram, not YouTube
HOOK = 30.0       # seconds counted as the opening of a long video

def load_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.reader(fh):
            nums = []
            for c in r:
                c = c.strip().replace("%", "").replace(",", "")
                try: nums.append(float(c))
                except ValueError: nums.append(None)
            vals = [n for n in nums if n is not None]
            if len(vals) >= 2: rows.append((vals[0], vals[1]))
    return rows

def main():
    if hasattr(sys.stdout, "reconfigure"):   # Windows pipes default to cp1252, which cannot print ₹ or emoji
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    tr = a[a.index("--transcript") + 1] if "--transcript" in a else None
    files = [x for x in a if not x.startswith("--") and x != tr]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    rows = load_csv(files[0])
    if len(rows) < 8: print("could not read at least 8 data points from that csv"); sys.exit(1)
    xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    pct_axis = max(xs) <= 100.5
    dur = None
    if "--duration" in a: dur = float(a[a.index("--duration") + 1])
    elif not pct_axis: dur = max(xs)
    if dur is not None and dur < LONG_MIN:
        msg = (f"This video is {dur:.0f}s long. retention.py reads long-form YouTube retention, and our "
               f"YouTube is long-form only. Short-form goes on Instagram and is judged there: average "
               f"watch time and sends per reach (review.md).")
        print(json.dumps({"error": "short-form", "duration": dur, "message": msg}) if as_json else f"\n  {msg}\n")
        sys.exit(2)
    def at(x): return (x / 100.0 * dur) if (pct_axis and dur) else x
    start = ys[0] or 100.0
    # HOOK: the first 30 seconds, or the first 10% when the axis is a percentage and we have no duration
    cutoff = HOOK if not pct_axis else (HOOK / dur * 100 if dur else 10.0)
    hook_end = min((y for x, y in rows if x <= cutoff), default=start)
    hook_leak = start - hook_end
    drops = []
    for i in range(1, len(rows)):
        d = ys[i - 1] - ys[i]
        span = xs[i] - xs[i - 1] or 1
        drops.append((d / span, xs[i - 1], xs[i], d))
    drops.sort(reverse=True)
    cliffs = [{"from": round(a1, 2), "to": round(b1, 2), "lost": round(d, 2),
               "at_seconds": round(at(a1), 1) if (not pct_axis or dur) else None}
              for _, a1, b1, d in drops[:5] if d > 0.8]
    # SLIDE: the steady bleed, so the cliffs (already reported) are left out of the average
    cliff_starts = {c["from"] for c in cliffs}
    mid = [r for r, x0, _, _ in drops if x0 >= cutoff and round(x0, 2) not in cliff_starts]
    slide = sum(mid) / len(mid) if mid else 0
    # per minute when we know the timescale: x is seconds, or percent of a known duration
    per_min = slide * 60 if not pct_axis else (slide * 100 / dur * 60 if dur else None)
    said = {}
    if tr and os.path.exists(tr):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
        from deadair import load as load_cues
        cues = load_cues(tr)
        for c in cliffs:
            if c["at_seconds"] is None: continue
            t = c["at_seconds"]
            near = [q[2] for q in cues if q[0] <= t + 4 and q[1] >= t - 4]
            said[str(c["from"])] = " ".join(near)[:140]
    out = {"points": len(rows), "duration": dur, "start": start, "hook_leak": round(hook_leak, 2),
           "end": ys[-1], "cliffs": cliffs, "slide_per_unit": round(slide, 3),
           "slide_per_minute": round(per_min, 2) if per_min is not None else None, "said": said}
    if as_json: print(json.dumps(out, indent=1)); return
    print(f"\n  {files[0]}   {len(rows)} points   {ys[0]:.1f}% -> {ys[-1]:.1f}%\n")
    if dur is None:
        print("  NOTE        no --duration, so the opening is taken as the first 10% and drops have no")
        print("              timestamps. Pass the video's length in seconds.\n")
    verdict = "healthy" if hook_leak < 25 else "leaking" if hook_leak < 40 else "severe"
    opening = "the first 30s" if dur else "the first 10%"
    print(f"  HOOK LEAK   {hook_leak:.1f}% lost in {opening}   [{verdict}]")
    print(f"              under 25 is healthy for a long video. Fix the first line before anything else.\n")
    print("  CLIFFS      the moments people actually left")
    for c in cliffs:
        where = f"{c['at_seconds']:.0f}s" if c["at_seconds"] is not None else f"{c['from']}"
        print(f"    -{c['lost']:5.1f}%  at {where:>8}" + (f"   \"{said.get(str(c['from']),'')}\"" if said else ""))
    if not cliffs: print("    none steeper than 0.8% - the loss is all slide, not moments")
    rate = f"{per_min:.2f}% per minute" if per_min is not None else f"{slide:.3f}% per 1% of the runtime"
    print(f"\n  SLIDE       {rate} across the middle, cliffs left out")
    print( "              a flat slide is pacing, not content. Cut the middle, do not rewrite it.\n")

if __name__ == "__main__":
    main()
