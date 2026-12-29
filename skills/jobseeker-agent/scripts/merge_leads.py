#!/usr/bin/env python3
"""Merge job leads returned by parallel scouts into one deduplicated list.

Usage: python merge_leads.py scout_1.json scout_2.json ... [--max-age-days 45]
Each file holds one scout's reply in the format from references/scout-brief.md.
Exit codes: 0 merged, 1 nothing usable, 2 bad arguments.
"""
import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

SUFFIXES = {"inc", "llc", "ltd", "corp", "corporation", "co", "company"}
STATUSES = {"open", "unconfirmed"}
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def words(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).split()


def job_key(lead):
    company = " ".join(w for w in words(lead["company"]) if w not in SUFFIXES)
    city = " ".join(words((lead.get("location") or "").split(",")[0]))
    return company, " ".join(words(lead["title"])), city


def url_keys(lead):
    found = set()
    for field in ("url", "employer_url"):
        parts = urlsplit(lead.get(field) or "")
        if parts.netloc:
            # The query stays: many job sites put the job's ID there.
            host = parts.netloc.lower().removeprefix("www.")
            found.add((host, parts.path.rstrip("/"), parts.query))
    return found


def find(lead, merged, by_url, by_job):
    """Return the position of the same job in merged, or None."""
    for key in url_keys(lead):
        if key in by_url:
            return by_url[key]
    for position in by_job.get(job_key(lead), []):
        # Two different employer links mean two openings with the same title.
        if not (lead["employer_url"] and merged[position]["employer_url"]):
            return position
    return None


def load(path, problems):
    """Return (scout name, reply dict) or None. Tolerates text around the JSON."""
    try:
        text = path.read_text(encoding="utf-8-sig")
        reply = json.loads(text[text.index("{"):text.rindex("}") + 1])
        if not isinstance(reply, dict) or not isinstance(reply.get("leads"), list):
            raise ValueError("no leads list")
    except (OSError, ValueError) as error:
        problems.append(f"{path.name}: could not be read ({error}). Run that scout again.")
        return None
    return str(reply.get("scout") or path.stem), reply


def clean(lead, scout, cutoff, problems):
    """Return a normalized lead, 'stale', or None if unusable."""
    if not isinstance(lead, dict) or not all(isinstance(lead.get(k), str) and lead[k].strip()
                                            for k in ("title", "company", "url")):
        problems.append(f"{scout}: a lead without title, company and url was left out")
        return None
    posted = lead.get("posted")
    if posted is not None:
        try:
            if not (isinstance(posted, str) and DATE.fullmatch(posted)):
                raise ValueError
            if date.fromisoformat(posted) < cutoff:
                return "stale"
        except ValueError:
            problems.append(f"{scout}: date '{posted}' on '{lead['title']}' is not YYYY-MM-DD, treated as unknown")
            posted = None
    status = lead.get("status") if lead.get("status") in STATUSES else "unconfirmed"
    if status == "open" and not lead.get("employer_url"):
        status = "unconfirmed"
    must = lead.get("must_haves")
    return {
        "title": lead["title"].strip(), "company": lead["company"].strip(),
        "location": lead.get("location"), "url": lead["url"].strip(),
        "employer_url": lead.get("employer_url"), "posted": posted, "pay": lead.get("pay"),
        "status": status, "must_haves": [str(m) for m in must] if isinstance(must, list) else [],
        "found_by": [f"{scout}: {lead.get('source') or 'unknown source'}"],
    }


def combine(old, new):
    for field in ("location", "employer_url", "posted", "pay"):
        old[field] = old[field] or new[field]
    if new["status"] == "open":
        old["status"] = "open"
    if len(new["must_haves"]) > len(old["must_haves"]):
        old["must_haves"] = new["must_haves"]
    old["found_by"] += new["found_by"]


def cell(value):
    return str(value if value not in (None, "") else "not stated").replace("|", "/").replace("\n", " ")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--max-age-days", type=int, default=45)
    parser.add_argument("--today", type=date.fromisoformat, default=date.today(), help=argparse.SUPPRESS)
    args = parser.parse_args()
    cutoff = args.today - timedelta(days=args.max_age_days)

    problems, merged, by_url, by_job = [], [], {}, {}
    searched, unreadable = [], []
    returned = stale = invalid = scouts = 0
    for path in args.files:
        loaded = load(path, problems)
        if not loaded:
            continue
        scout, reply = loaded
        scouts += 1
        searched += [f"{s} ({scout})" for s in reply.get("searched") or []]
        unreadable += [u for u in reply.get("unreadable") or [] if isinstance(u, dict)]
        for raw in reply["leads"]:
            returned += 1
            lead = clean(raw, scout, cutoff, problems)
            if lead == "stale":
                stale += 1
                continue
            if not lead:
                invalid += 1
                continue
            position = find(lead, merged, by_url, by_job)
            if position is None:
                position = len(merged)
                merged.append(lead)
                by_job.setdefault(job_key(lead), []).append(position)
            else:
                combine(merged[position], lead)
            for key in url_keys(lead):
                by_url[key] = position

    merged.sort(key=lambda l: (l["status"] != "open", -(date.fromisoformat(l["posted"]).toordinal()
                                                        if l["posted"] else 0), l["company"].lower()))
    print(f"Scouts read: {scouts} of {len(args.files)}. Leads returned: {returned}. "
          f"Unique: {len(merged)}. Duplicates merged: {returned - stale - invalid - len(merged)}. "
          f"Dropped as older than {args.max_age_days} days: {stale}. Left out as incomplete: {invalid}.")
    if merged:
        print("\n| # | Title | Company | Location | Posted | Pay | Status | Must-haves | Link | Found by |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for number, lead in enumerate(merged, 1):
            row = (number, lead["title"], lead["company"], lead["location"], lead["posted"], lead["pay"],
                   "open" if lead["status"] == "open" else "not confirmed open",
                   "; ".join(lead["must_haves"]), lead["employer_url"] or lead["url"],
                   "; ".join(lead["found_by"]))
            print("| " + " | ".join(cell(v) for v in row) + " |")
    print("\n## Sources searched")
    print("\n".join(f"- {s}" for s in searched) or "None reported")
    if unreadable:
        print("\n## Could not be read (give these to the user to search by hand)")
        for item in unreadable:
            print(f"- {cell(item.get('source'))}: {cell(item.get('reason'))}. Search: {cell(item.get('search'))}")
    if problems:
        print("\n## Problems")
        print("\n".join(f"- {p}" for p in problems))
    sys.exit(0 if scouts else 1)


if __name__ == "__main__":
    main()
