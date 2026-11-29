#!/usr/bin/env python3
"""
Update src/data/pending-sync.md AND src/data/pending-sync.json so administrators
can preview EVERY proposed publication, grant, researcher, and follow-on alert
and choose what to include/exclude before publishing — either on /admin-sync
or inside Pages CMS.
"""

import argparse
import datetime as dt
import html
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PENDING_MD_PATH = os.path.join(ROOT, "src", "data", "pending-sync.md")
PENDING_JSON_PATH = os.path.join(ROOT, "src", "data", "pending-sync.json")


def norm_text(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def norm_doi(raw: str) -> str:
    s = (raw or "").strip().lower()
    s = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s)
    s = re.sub(r"^doi:\s*", "", s)
    return s.strip().rstrip(".")


def git_show_text(ref: str, rel_path: str) -> str | None:
    try:
        res = subprocess.run(
            ["git", "show", f"{ref}:{rel_path}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        return res.stdout
    except Exception:
        return None


def git_show_json(ref: str, rel_path: str):
    txt = git_show_text(ref, rel_path)
    if txt is None:
        return None
    try:
        return json.loads(txt)
    except Exception:
        return None


def git_added_people(base_ref: str, head_ref: str) -> list[dict]:
    """Find newly added src/content/people/*.md files between base_ref and head_ref."""
    try:
        res = subprocess.run(
            ["git", "diff", "--name-status", f"{base_ref}..{head_ref}", "--", "src/content/people/"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except Exception:
        return []

    added = []
    for line in res.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 2 or not parts[0].startswith("A"):
            continue
        rel_path = parts[1].strip()
        if not rel_path.endswith(".md"):
            continue
        slug = os.path.splitext(os.path.basename(rel_path))[0]
        raw = git_show_text(head_ref, rel_path) or ""

        def fm_val(key: str) -> str:
            m = re.search(rf"^{re.escape(key)}:\s*(.+)$", raw, re.M)
            if not m:
                return ""
            v = m.group(1).strip()
            if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                try:
                    return json.loads(v) if v.startswith('"') else v[1:-1]
                except Exception:
                    return v.strip("\"'")
            return v

        added.append({
            "slug": slug,
            "name": fm_val("name") or slug.replace("-", " ").title(),
            "summary": fm_val("summary"),
            "orcid": fm_val("orcid"),
            "path": rel_path,
        })
    return added


def load_people_names(ref: str) -> dict[str, str]:
    """Map slug -> display name from local src/content/people/."""
    names = {}
    people_dir = os.path.join(ROOT, "src", "content", "people")
    if os.path.isdir(people_dir):
        for fn in os.listdir(people_dir):
            if not fn.endswith(".md"):
                continue
            slug = fn[:-3]
            raw = open(os.path.join(people_dir, fn), encoding="utf-8").read(800)
            m = re.search(r"^name:\s*(.+)$", raw, re.M)
            if m:
                v = m.group(1).strip()
                try:
                    names[slug] = json.loads(v) if v.startswith('"') else v.strip("\"'")
                except Exception:
                    names[slug] = v.strip("\"'")
            else:
                names[slug] = slug.replace("-", " ").title()
    return names


def extract_structured_diff(base_ref: str, head_ref: str) -> dict:
    """Build structured lists of new publications, new grants, new researchers, and alerts."""
    people_names = load_people_names(base_ref)

    base_pubs = git_show_json(base_ref, "src/data/publications.json") or []
    head_pubs = git_show_json(head_ref, "src/data/publications.json") or []
    base_dois = {norm_doi(p.get("doiUrl") or "") for p in base_pubs if p.get("doiUrl")}
    base_ptitles = {norm_text(p.get("title") or p.get("citation") or "") for p in base_pubs}

    new_pubs = []
    for p in head_pubs:
        d = norm_doi(p.get("doiUrl") or "")
        t = norm_text(p.get("title") or p.get("citation") or "")
        if (d and d not in base_dois) or (not d and t and t not in base_ptitles):
            slugs = p.get("scrcAuthors") or []
            new_pubs.append({
                "doi": d,
                "doiUrl": (p.get("doiUrl") or "").strip(),
                "title": (p.get("title") or p.get("citation") or "Untitled").strip(),
                "journal": (p.get("journal") or "").strip(),
                "pubDate": (p.get("pubDate") or "").strip(),
                "year": p.get("year") or "",
                "sussexLeadAuthor": bool(p.get("sussexLeadAuthor")),
                "scrcAuthors": [{"slug": s, "name": people_names.get(s, s.replace("-", " ").title())} for s in slugs],
                "interests": p.get("interests") or [],
            })

    base_grants = git_show_json(base_ref, "src/data/grants.json") or []
    head_grants = git_show_json(head_ref, "src/data/grants.json") or []
    base_gtitles = {norm_text(g.get("title") or "") for g in base_grants if g.get("title")}

    new_grants = []
    for g in head_grants:
        gt = norm_text(g.get("title") or "")
        if gt and gt not in base_gtitles:
            members = g.get("scrcMembers") or []
            new_grants.append({
                "title": (g.get("title") or "").strip(),
                "funder": (g.get("funder") or "").strip(),
                "amount": g.get("amount"),
                "currency": g.get("currency") or "GBP",
                "startDate": (g.get("startDate") or "").strip(),
                "endDate": (g.get("endDate") or "").strip(),
                "active": bool(g.get("active")),
                "scrcMembers": [{"slug": s, "name": people_names.get(s, s.replace("-", " ").title())} for s in members],
                "sources": g.get("sources") or [],
            })

    new_researchers = git_added_people(base_ref, head_ref)

    head_digest = git_show_json(head_ref, "src/data/newsletter-digest.json") or {}
    unverified_follow_on = head_digest.get("unverifiedAlerts") or []
    since_counts = (head_digest.get("windows") or {}).get("since_last", {}).get("counts") or {}

    return {
        "newPublications": new_pubs,
        "newGrants": new_grants,
        "newResearchers": new_researchers,
        "unverifiedFollowOn": unverified_follow_on,
        "newsletterCounts": since_counts,
    }


def md_inline_to_html(text: str) -> str:
    s = html.escape(text)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2" target="_blank">\1</a>', s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(^|[^*])\*([^*\n]+)\*", r"\1<em>\2</em>", s)
    return s


def simple_md_to_html(md_text: str) -> str:
    lines = (md_text or "").splitlines()
    out = []
    in_ul = False

    def close_ul():
        nonlocal in_ul
        if in_ul:
            out.append("</ul>")
            in_ul = False

    for raw in lines:
        stripped = raw.strip()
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
    parser = argparse.ArgumentParser(description="Update pending-sync.json and pending-sync.md.")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["pending", "approved", "dismissed", "up_to_date"],
    )
    parser.add_argument("--summary-file", default="", help="Path to Markdown sync summary")
    parser.add_argument("--pr-number", default="", help="Open PR number (e.g. 1)")
    parser.add_argument("--pr-url", default="", help="GitHub PR URL")
    parser.add_argument("--preview-url", default="", help="Optional Cloudflare Pages branch preview URL")
    parser.add_argument("--base-ref", default="origin/main", help="Base git ref for structured diff")
    parser.add_argument("--head-ref", default="origin/auto/sync-publications", help="Head git ref for structured diff")
    parser.add_argument("--actor", default="", help="Who approved/dismissed")
    parser.add_argument("--note", default="", help="Optional extra status note")
    args = parser.parse_args()

    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    now_human = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pr_num_str = str(args.pr_number or "").strip().lstrip("#")
    pr_num_int = int(pr_num_str) if pr_num_str.isdigit() else None
    pr_display = f"#{pr_num_str}" if pr_num_str else ""
    pr_url = (args.pr_url or "").strip() or (
        f"https://github.com/SiFTW/SCRC-website/pull/{pr_num_str}" if pr_num_str else ""
    )
    preview_url = (args.preview_url or "").strip()

    diff_data = {
        "newPublications": [],
        "newGrants": [],
        "newResearchers": [],
        "unverifiedFollowOn": [],
        "newsletterCounts": {},
    }

    if args.mode == "pending":
        diff_data = extract_structured_diff(args.base_ref, args.head_ref)
        n_p = len(diff_data["newPublications"])
        n_g = len(diff_data["newGrants"])
        n_r = len(diff_data["newResearchers"])
        status = f"Pending Approval ({pr_display}) — {n_p} papers, {n_g} grants, {n_r} researchers" if pr_display else "Pending Approval"
        summary_md = ""
        if args.summary_file and os.path.exists(args.summary_file):
            summary_md = open(args.summary_file, encoding="utf-8").read()
        intro = (
            '<p><strong>New updates are ready for review!</strong> '
            'For the easiest checkbox review experience, open the dedicated '
            '<a href="https://sussexcancer.org/admin-sync" target="_blank">Admin Sync &amp; Review Dashboard (/admin-sync)</a>. '
            'Or approve directly here by changing <strong>Action</strong> to <em>Approve &amp; Publish Pending Updates</em> and clicking <strong>Save</strong>.</p>'
        )
        body_html = intro + "\n" + (simple_md_to_html(summary_md) if summary_md else "")
    elif args.mode == "approved":
        who = f" by {args.actor}" if args.actor else ""
        status = f"Approved & Published ({now_human})"
        extra = f"<p>{html.escape(args.note)}</p>" if args.note else ""
        body_html = (
            f"<p><strong>Updates approved and published{html.escape(who)}!</strong> "
            f"The live website at <strong>sussexcancer.org</strong> will update in ~1 minute.</p>"
            f"{extra}"
        )
        pr_display = ""
        pr_num_int = None
        pr_url = ""
        preview_url = ""
    elif args.mode == "dismissed":
        status = f"Dismissed ({now_human}) — no pending updates"
        body_html = "<p>The pending sync batch was dismissed without publishing changes.</p>"
        pr_display = ""
        pr_num_int = None
        pr_url = ""
        preview_url = ""
    else:
        status = f"Up to date — no new updates found ({now_human})"
        body_html = "<p><strong>Everything is up to date.</strong> The latest sync found no new publications, grants, or researchers to add.</p>"
        pr_display = ""
        pr_num_int = None
        pr_url = ""
        preview_url = ""

    # 1. Write structured JSON for /admin-sync
    payload = {
        "mode": args.mode,
        "status": status,
        "lastSyncAt": now_iso,
        "lastSyncDisplay": now_human,
        "prNumber": pr_num_int,
        "prUrl": pr_url,
        "previewUrl": preview_url,
        "actor": args.actor or "",
        "note": args.note or "",
        **diff_data,
    }
    with open(PENDING_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    # 2. Write Markdown for Pages CMS fallback view
    frontmatter = [
        "---",
        f"status: {json.dumps(status, ensure_ascii=False)}",
        f"lastUpdated: {json.dumps(now_human, ensure_ascii=False)}",
        f"prNumber: {json.dumps(pr_display, ensure_ascii=False)}",
        f"previewUrl: {json.dumps(preview_url or pr_url, ensure_ascii=False)}",
        'action: "none"',
        'excludeResearchers: ""',
        'excludeDois: ""',
        "---",
        "",
        body_html.strip(),
        "",
    ]
    with open(PENDING_MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(frontmatter))

    print(
        f"Updated pending-sync.json & pending-sync.md -> mode={args.mode}, "
        f"pubs={len(diff_data['newPublications'])}, grants={len(diff_data['newGrants'])}, "
        f"researchers={len(diff_data['newResearchers'])}"
    )


if __name__ == "__main__":
    main()
