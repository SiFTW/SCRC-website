#!/usr/bin/env python3
"""
Update src/data/pending-sync.md so non-GitHub administrators can preview,
optionally exclude items from, and approve/publish automated sync Pull Requests
directly inside Pages CMS.
"""

import argparse
import datetime as dt
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PENDING_PATH = os.path.join(ROOT, "src", "data", "pending-sync.md")


def md_inline_to_html(text: str) -> str:
    s = html.escape(text)
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
        r'<a href="\2" target="_blank">\1</a>',
        s,
    )
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(^|[^*])\*([^*\n]+)\*", r"\1<em>\2</em>", s)
    return s


def simple_md_to_html(md_text: str) -> str:
    """Convert sync-summary Markdown to clean HTML for Pages CMS rich-text preview."""
    lines = (md_text or "").splitlines()
    out = []
    in_ul = False

    def close_ul():
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    for raw in lines:
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            close_ul()
            continue
        if re.match(r"^---+$", stripped):
            close_ul()
            out.append("<hr />")
            continue
        hm = re.match(r"^(#{2,4})\s+(.*)$", stripped)
        if hm:
            close_ul()
            lvl = min(len(hm.group(1)) + 1, 4)
            out.append(f"<h{lvl}>{md_inline_to_html(hm.group(2))}</h{lvl}>")
            continue
        if stripped.startswith("> "):
            close_ul()
            out.append(f"<blockquote><p>{md_inline_to_html(stripped[2:])}</p></blockquote>")
            continue
        lm = re.match(r"^[-*]\s+(.*)$", stripped)
        if lm:
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{md_inline_to_html(lm.group(1))}</li>")
            continue
        close_ul()
        out.append(f"<p>{md_inline_to_html(stripped)}</p>")

    close_ul()
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Update src/data/pending-sync.md for Pages CMS.")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["pending", "approved", "dismissed", "up_to_date"],
    )
    parser.add_argument("--summary-file", default="", help="Path to Markdown sync summary (for pending mode)")
    parser.add_argument("--pr-number", default="", help="Open PR number (e.g. 12)")
    parser.add_argument("--preview-url", default="", help="Optional Cloudflare Pages preview URL")
    parser.add_argument("--actor", default="", help="Who approved/dismissed (optional)")
    parser.add_argument("--note", default="", help="Optional extra status note")
    args = parser.parse_args()

    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pr_num = str(args.pr_number or "").strip()
    pr_display = f"#{pr_num}" if pr_num and not pr_num.startswith("#") else pr_num
    preview_url = (args.preview_url or "").strip()

    if args.mode == "pending":
        status = f"Pending Approval ({pr_display})" if pr_display else "Pending Approval"
        summary_md = ""
        if args.summary_file and os.path.exists(args.summary_file):
            summary_md = open(args.summary_file, encoding="utf-8").read()
        intro = (
            "<p><strong>New updates are ready for your review.</strong> "
            "Check the proposed publications, grants, newly discovered researchers, and newsletter digest below. "
            "To publish everything live to <strong>sussexcancer.org</strong>, change <strong>Action</strong> above to "
            "<em>Approve &amp; Publish Pending Updates</em> and click <strong>Save</strong>.</p>"
        )
        if preview_url:
            intro += (
                f'<p><strong>Live Preview Site:</strong> '
                f'<a href="{html.escape(preview_url)}" target="_blank">{html.escape(preview_url)}</a></p>'
            )
        body_html = intro + "\n" + (simple_md_to_html(summary_md) if summary_md else "")
    elif args.mode == "approved":
        who = f" by {args.actor}" if args.actor else ""
        status = f"Approved & Published ({now_utc})"
        extra = f"<p>{html.escape(args.note)}</p>" if args.note else ""
        body_html = (
            f"<p><strong>Updates approved and published{html.escape(who)}!</strong> "
            f"The live website at <strong>sussexcancer.org</strong> (including <code>/publications</code>, "
            f"researcher profiles, and <code>/newsletter-digest</code>) will update automatically in ~1 minute.</p>"
            f"{extra}"
            f"<p>To check for new publications and grants again anytime, change <strong>Action</strong> to "
            f"<em>Run Sync Now</em> and click <strong>Save</strong>.</p>"
        )
        pr_display = ""
        preview_url = ""
    elif args.mode == "dismissed":
        status = f"Dismissed ({now_utc}) — no pending updates"
        body_html = (
            "<p>The pending sync batch was dismissed without publishing changes to the live website.</p>"
            "<p>A fresh check will run automatically next Monday, or you can choose <em>Run Sync Now</em> above and click <strong>Save</strong>.</p>"
        )
        pr_display = ""
        preview_url = ""
    else:
        status = f"Up to date — no new updates found ({now_utc})"
        body_html = (
            "<p><strong>Everything is up to date.</strong> The latest sync did not find any new publications, "
            "grants, or researchers to add.</p>"
            "<p>The next automatic check runs on Monday at 07:00 UTC, or choose <em>Run Sync Now</em> above and click <strong>Save</strong> anytime.</p>"
        )
        pr_display = ""
        preview_url = ""

    frontmatter = [
        "---",
        f"status: {json.dumps(status, ensure_ascii=False)}",
        f"lastUpdated: {json.dumps(now_utc, ensure_ascii=False)}",
        f"prNumber: {json.dumps(pr_display, ensure_ascii=False)}",
        f"previewUrl: {json.dumps(preview_url, ensure_ascii=False)}",
        'action: "none"',
        'excludeResearchers: ""',
        'excludeDois: ""',
        "---",
        "",
        body_html.strip(),
        "",
    ]

    with open(PENDING_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(frontmatter))
    print(f"Updated {PENDING_PATH} -> mode={args.mode}, status={status!r}")


if __name__ == "__main__":
    main()
