#!/usr/bin/env python3
"""
Create a new SCRC themed meeting Markdown file in src/content/events/
using defaults from src/data/event-templates.json.

Accepts UK local time (Europe/London) for start/end times and automatically
converts to UTC ISO-8601 (handling GMT/BST cleanly), so administrators never
have to do manual timezone math.
"""

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_PATH = os.path.join(ROOT, "src", "data", "event-templates.json")
EVENTS_DIR = os.path.join(ROOT, "src", "content", "events")
UK_TZ = ZoneInfo("Europe/London")
UTC_TZ = ZoneInfo("UTC")


def parse_uk_date(raw: str) -> dt.date:
    s = (raw or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ValueError(
        f"Invalid meeting date {raw!r}. Please use YYYY-MM-DD (for example: 2027-01-14)."
    )


def parse_hm(raw: str, field_label: str) -> tuple[int, int]:
    s = (raw or "").strip()
    m = re.match(r"^(\d{1,2}):(\d{2})$", s)
    if not m:
        raise ValueError(
            f"Invalid {field_label} {raw!r}. Please use 24-hour HH:MM format (for example: 10:00 or 14:30)."
        )
    hour, minute = int(m.group(1)), int(m.group(2))
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(f"Invalid {field_label} {raw!r}: hour must be 00–23 and minute 00–59.")
    return hour, minute


def to_utc_iso(d: dt.date, hour: int, minute: int) -> str:
    local_dt = dt.datetime(d.year, d.month, d.day, hour, minute, tzinfo=UK_TZ)
    return local_dt.astimezone(UTC_TZ).strftime("%Y-%m-%dT%H:%M:%SZ")


def unique_event_path(slug_prefix: str, d: dt.date) -> str:
    base = f"{slug_prefix}-{d.isoformat()}"
    candidate = os.path.join(EVENTS_DIR, f"{base}.md")
    if not os.path.exists(candidate):
        return candidate
    n = 2
    while True:
        candidate = os.path.join(EVENTS_DIR, f"{base}-{n}.md")
        if not os.path.exists(candidate):
            return candidate
        n += 1


def format_extra_notes_html(notes: str) -> str:
    cleaned = (notes or "").strip()
    if not cleaned:
        return ""
    # If already contains HTML paragraphs/tags, preserve; otherwise wrap paragraphs safely
    if re.search(r"<(?:p|ul|ol|h[2-4]|a)\b", cleaned, re.I):
        return cleaned
    paras = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
    rendered = []
    for p in paras:
        escaped = html.escape(p).replace("\n", "<br />")
        rendered.append(f"<p>{escaped}</p>")
    return "\n".join(rendered)


def main():
    parser = argparse.ArgumentParser(description="Create a themed SCRC meeting event from a template.")
    parser.add_argument("--template", required=True, help="Template key (blood, brain, breast, fatigue, computational)")
    parser.add_argument("--date", required=True, help="Meeting date (YYYY-MM-DD or DD/MM/YYYY)")
    parser.add_argument("--start-time", default="", help="Optional UK start time HH:MM (defaults to template)")
    parser.add_argument("--end-time", default="", help="Optional UK end time HH:MM (defaults to template)")
    parser.add_argument("--location", default="", help="Optional location override (defaults to template)")
    parser.add_argument("--extra-notes", default="", help="Optional extra speaker/agenda details")
    parser.add_argument("--dry-run", action="store_true", help="Print generated Markdown without writing file")
    args = parser.parse_args()

    templates = json.load(open(TEMPLATES_PATH, encoding="utf-8"))
    by_key = {t["key"]: t for t in templates}
    key = args.template.strip().lower()
    if key not in by_key:
        raise SystemExit(f"Unknown template {args.template!r}. Valid keys: {', '.join(by_key.keys())}")
    tpl = by_key[key]

    meeting_date = parse_uk_date(args.date)
    sh, sm = parse_hm(args.start_time or tpl.get("defaultStartTime") or "10:00", "start time")
    if args.end_time.strip():
        eh, em = parse_hm(args.end_time, "end time")
    elif args.start_time.strip():
        # If admin overrode start time only, default duration to 1 hour
        end_dt = dt.datetime(meeting_date.year, meeting_date.month, meeting_date.day, sh, sm) + dt.timedelta(hours=1)
        eh, em = end_dt.hour, end_dt.minute
    else:
        eh, em = parse_hm(tpl.get("defaultEndTime") or "11:00", "end time")

    start_iso = to_utc_iso(meeting_date, sh, sm)
    end_iso = to_utc_iso(meeting_date, eh, em)

    title = tpl["title"]
    location = (args.location or "").strip() or tpl.get("location") or ""
    excerpt = tpl.get("excerpt") or ""
    image = tpl.get("image") or ""
    categories = tpl.get("categories") or ["themes"]
    tags = tpl.get("tags") or [key]
    body = (tpl.get("body") or "").strip()
    extra_html = format_extra_notes_html(args.extra_notes)
    if extra_html:
        body = f"{body}\n\n{extra_html}" if body else extra_html

    lines = [
        "---",
        f"title: {json.dumps(title, ensure_ascii=False)}",
        f"startDate: {start_iso}",
        f"endDate: {end_iso}",
        f"location: {json.dumps(location, ensure_ascii=False)}",
        f"excerpt: {json.dumps(excerpt, ensure_ascii=False)}",
        "featured: false",
    ]
    if image:
        lines.append(f"image: {json.dumps(image, ensure_ascii=False)}")
    lines.append(f"categories: {json.dumps(categories, ensure_ascii=False)}")
    lines.append(f"tags: {json.dumps(tags, ensure_ascii=False)}")
    lines.append("---")
    lines.append("")
    lines.append(body)
    lines.append("")
    content = "\n".join(lines)

    out_path = unique_event_path(tpl.get("slugPrefix") or f"scrc-{key}-meeting", meeting_date)
    rel_path = os.path.relpath(out_path, ROOT)

    if args.dry_run:
        print(f"DRY RUN -> {rel_path}\n")
        print(content)
    else:
        os.makedirs(EVENTS_DIR, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created {rel_path} ({title} on {meeting_date.isoformat()} {sh:02d}:{sm:02d}-{eh:02d}:{em:02d} UK)")

    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"file_path={rel_path}\n")
            out.write(f"event_title={title}\n")
            out.write(f"meeting_date={meeting_date.isoformat()}\n")


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
