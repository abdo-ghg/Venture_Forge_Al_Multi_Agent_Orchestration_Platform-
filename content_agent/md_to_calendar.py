#!/usr/bin/env python3
"""
Convert a content-plan .md (week tables) into a content-calendar .json
matching the scheduler template.

Usage:
    python md_to_calendar.py content-plan.md -o content-calendar.json
    python md_to_calendar.py content-plan.md --skip-past --id-prefix skyline
"""
import argparse
import json
import re
import sys
from datetime import date as date_cls, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo  # on Windows: pip install tzdata

# ---------------- CONFIG: edit these ----------------
LOCAL_TZ = "Africa/Cairo"

# platform -> channel_id in your scheduler (fill the missing ones)
CHANNEL_IDS = {
    "twitter": "6afae7e0ece6dfde5fe2eaa3",
    "linkedin": "",
    "instagram": "",
}

# default local posting time per platform (HH:MM, LOCAL_TZ)
DEFAULT_TIMES = {
    "linkedin": "09:00",
    "twitter": "17:00",
    "instagram": "19:00",
}

MODE = "customScheduled"
# ----------------------------------------------------

PLATFORM_MAP = {
    "x/twitter": "twitter",
    "twitter": "twitter",
    "x": "twitter",
    "linkedin": "linkedin",
    "instagram": "instagram",
}


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}

WEEK_RE = re.compile(
    r"Week\s*\d+\s*[:\-\u2013]\s*([A-Za-z]+)\s+(\d{1,2})\s*[-\u2013]\s*(?:([A-Za-z]+)\s+)?(\d{1,2}),?\s*(\d{4})?"
)


def parse_week(line: str, default_year: int):
    m = WEEK_RE.search(line)
    if not m:
        return None
    y = int(m.group(5) or default_year)
    m1 = MONTHS[m.group(1)[:3].lower()]
    m2 = MONTHS[(m.group(3) or m.group(1))[:3].lower()]
    return date_cls(y, m1, int(m.group(2))), date_cls(y, m2, int(m.group(4)))


def parse_tables(md: str, default_year: int):
    """Yield (row dict, week_range) for every markdown table row."""
    header, week = None, None
    for line in md.splitlines():
        line = line.rstrip()
        if not line.startswith("|"):
            header = None
            w = parse_week(line, default_year)
            if w:
                week = w
            continue
        cells = split_row(line)
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue  # separator row
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if len(cells) == len(header):
            yield dict(zip(header, cells)), week


def clean_hook(raw: str) -> str:
    text = re.sub(r"\*\*", "", raw)  # markdown bold
    text = re.sub(r"^\s*Hook\s*[A-Z0-9]\s*:\s*", "", text, flags=re.I)  # A/B label
    text = re.sub(r"\s*\((?:visual|note)[^)]*\)\s*$", "", text, flags=re.I)
    return text.strip().strip('"\u201c\u201d').strip()


def parse_date(cell: str, year: int, week=None):
    # "Mon, Nov 23"  (month name in the cell)
    m = re.search(r"([A-Za-z]{3})[a-z]*\.?,?\s+(\d{1,2})\b", cell)
    if m and m.group(1).lower() in MONTHS:
        return datetime.strptime(f"{m.group(1)} {m.group(2)} {year}", "%b %d %Y").date()
    # "Mon 23" / "Tue 1"  (day number only: resolve inside the week range)
    m = re.search(r"\b(\d{1,2})\b", cell)
    if m and week:
        day, d = int(m.group(1)), week[0]
        while d <= week[1]:
            if d.day == day:
                return d
            d += timedelta(days=1)
    return None


def to_utc_iso(date, hhmm: str) -> str:
    h, m = map(int, hhmm.split(":"))
    local = datetime(date.year, date.month, date.day, h, m, tzinfo=ZoneInfo(LOCAL_TZ))
    return local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build(md: str, id_prefix: str, year: int | None, campaign: str | None):
    if year is None:
        ym = re.search(r"\b(20\d{2})\b", md)
        year = int(ym.group(1)) if ym else datetime.now().year
    if campaign is None:
        cm = re.search(r"^#+\s*Content Plan:\s*(.+)$", md, flags=re.M)
        campaign = cm.group(1).strip() if cm else "Campaign"

    posts, warnings, used = [], [], {}
    for row, week in parse_tables(md, year):
        chan = row.get("channel") or row.get("platform")
        if not chan or "date" not in row:
            continue
        date = parse_date(row["date"], year, week)
        platform = PLATFORM_MAP.get(chan.lower())
        if not date or not platform:
            warnings.append(f"skipped row (bad date/channel): {row.get('date')} / {chan}")
            continue

        n = len(posts) + 1
        pid = f"{id_prefix}_p{n:02d}"
        hook = clean_hook(row.get("topic/hook", ""))
        fmt = row.get("format", "").lower()

        post = {
            "post_id": pid,
            "channel_id": CHANNEL_IDS.get(platform, ""),
            "platform": platform,
            "due_at": to_utc_iso(date, DEFAULT_TIMES[platform]),  # shifted below if slot taken
            "mode": MODE,
            "text": hook,
            "media": [],
        }
        slot = (date, platform)
        used[slot] = used.get(slot, 0) + 1
        if used[slot] > 1:  # A/B variants on same day+channel: don't post at the same minute
            h, m = map(int, DEFAULT_TIMES[platform].split(":"))
            shifted = datetime(date.year, date.month, date.day, h, m) + timedelta(hours=4 * (used[slot] - 1))
            post["due_at"] = to_utc_iso(date, shifted.strftime("%H:%M"))
            warnings.append(f"{pid}: same day+channel as an earlier post (A/B variant?), shifted +{4*(used[slot]-1)}h, decide which one to keep")
        if "thread" in fmt:
            post["metadata"] = {"thread": [hook]}
            warnings.append(f"{pid}: thread has only the hook, write the remaining tweets")
        if any(k in fmt for k in ("reel", "carousel")):
            warnings.append(f"{pid}: {row.get('format')} needs media files in 'media'")
        if not post["channel_id"]:
            warnings.append(f"{pid}: no channel_id for {platform}")
        warnings.append(f"{pid}: text is just the hook from the plan, expand into the full post")
        posts.append(post)

    return {"campaign_name": campaign, "timezone_note": f"Times set in {LOCAL_TZ}, stored as UTC", "posts": posts}, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md_file")
    ap.add_argument("-o", "--output", default="content-calendar.json")
    ap.add_argument("--id-prefix", default="post")
    ap.add_argument("--year", type=int)
    ap.add_argument("--campaign-name")
    ap.add_argument("--skip-past", action="store_true", help="drop posts already past due")
    args = ap.parse_args()

    md = Path(args.md_file).read_text(encoding="utf-8")
    data, warnings = build(md, args.id_prefix, args.year, args.campaign_name)

    if args.skip_past:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        before = len(data["posts"])
        data["posts"] = [p for p in data["posts"] if p["due_at"] > now]
        print(f"skipped {before - len(data['posts'])} past-due posts", file=sys.stderr)

    Path(args.output).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(data['posts'])} posts -> {args.output}")
    for w in warnings:
        print("  !", w, file=sys.stderr)


if __name__ == "__main__":
    main()