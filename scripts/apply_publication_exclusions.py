#!/usr/bin/env python3
"""
Apply manual publication removals from src/data/publications-ignored.json.

Matches entries in `ignoredDois` (accepts full https://doi.org/... URLs,
doi:... prefixes, or bare 10.xxxx/... DOIs) and `ignoredTitles` (case-insensitive
exact or substring match; requires >= 15 alphanumeric characters for safety).

Removes matching entries from src/data/publications.json, records their DOIs
in `ignoredDois` so future weekly syncs never re-add them, and writes a clear
confirmation message to `lastResult` in src/data/publications-ignored.json.
"""

import datetime as dt
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBS_PATH = os.path.join(ROOT, "src", "data", "publications.json")
IGNORED_PATH = os.path.join(ROOT, "src", "data", "publications-ignored.json")


def norm_doi(raw: str) -> str:
    s = (raw or "").strip().lower()
    s = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s)
    s = re.sub(r"^doi:\s*", "", s)
    return s.strip().rstrip(".")


def norm_text(raw: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (raw or "").lower()).strip()


def main():
    ignored = json.load(open(IGNORED_PATH, encoding="utf-8"))
    raw_dois = [d for d in (ignored.get("ignoredDois") or []) if isinstance(d, str) and d.strip()]
    raw_titles = [t for t in (ignored.get("ignoredTitles") or []) if isinstance(t, str) and t.strip()]

    norm_dois = {norm_doi(d) for d in raw_dois if norm_doi(d)}
    safe_titles = [norm_text(t) for t in raw_titles if len(norm_text(t)) >= 15]
    too_short = [t for t in raw_titles if len(norm_text(t)) < 15]

    pubs = json.load(open(PUBS_PATH, encoding="utf-8"))
    kept = []
    removed = []

    for p in pubs:
        p_doi = norm_doi(p.get("doiUrl") or "")
        p_title = norm_text(p.get("title") or "")
        p_cit = norm_text(p.get("citation") or "")

        matched = False
        if p_doi and p_doi in norm_dois:
            matched = True
        elif safe_titles:
            for st in safe_titles:
                if (p_title and (st == p_title or st in p_title or p_title in st)) or (p_cit and st in p_cit):
                    matched = True
                    break

        if matched:
            removed.append(p)
            if p_doi and p_doi not in norm_dois:
                raw_dois.append(p_doi)
                norm_dois.add(p_doi)
        else:
            kept.append(p)

    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    ignored["ignoredDois"] = raw_dois
    ignored["ignoredTitles"] = raw_titles

    if removed:
        json.dump(kept, open(PUBS_PATH, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        sample_titles = "; ".join((r.get("title") or r.get("doiUrl") or "Untitled")[:70] for r in removed[:3])
        if len(removed) > 3:
            sample_titles += f" (+{len(removed) - 3} more)"
        msg = f"Removed {len(removed)} publication(s) on {now_utc}: {sample_titles}. Live site & newsletter digest updated."
        if too_short:
            msg += " (Note: ignored title entries shorter than 15 characters for safety.)"
        ignored["lastResult"] = msg
        json.dump(ignored, open(IGNORED_PATH, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(msg)
    else:
        if too_short:
            msg = f"No matching publications removed ({now_utc}). Note: title entries must be at least 15 characters long."
            ignored["lastResult"] = msg
            json.dump(ignored, open(IGNORED_PATH, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            print(msg)
        else:
            print("No matching publications found in src/data/publications.json (ignore list already applied).")

    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"removed_count={len(removed)}\n")
            out.write(f"status_updated={'true' if (removed or too_short) else 'false'}\n")


if __name__ == "__main__":
    main()
