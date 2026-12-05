"""Check every restructured page against schema/metadata-schema.yaml.

An automated script that a CI job can run on each pull request. It fails if a
page is missing a required field, uses a value outside the allowed list, or is
past its review date.

Usage: python scripts/validate.py [--today YYYY-MM-DD]
"""

import argparse
import datetime as dt
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def front_matter(text):
    if not text.startswith("---\n"):
        return None
    return yaml.safe_load(text[4:text.index("\n---\n", 4)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", default=dt.date.today().isoformat())
    today = dt.date.fromisoformat(ap.parse_args().today)
    schema = yaml.safe_load((ROOT / "schema/metadata-schema.yaml").read_text())["fields"]
    pages = sorted((ROOT / "restructured").rglob("*.md"))
    names = {p.name for p in pages}
    problems = []

    for page in pages:
        rel = page.relative_to(ROOT)
        meta = front_matter(page.read_text())
        if meta is None:
            problems.append(f"{rel}: no front matter")
            continue
        ctype = meta.get("content_type")
        for field, rule in schema.items():
            needed = rule.get("required") or ctype in rule.get("required_for", [])
            value = meta.get(field)
            if needed and not value:
                problems.append(f"{rel}: missing {field}")
            allowed = rule.get("allowed")
            if allowed and value:
                values = value if isinstance(value, list) else [value]
                for v in values:
                    if v not in allowed:
                        problems.append(f"{rel}: {field} '{v}' not in {allowed}")
        body = page.read_text().split("\n---\n", 1)[1].lstrip("\n").split("\n", 1)[1]
        if meta.get("summary") and not body.lstrip("\n").startswith(str(meta["summary"]).strip()):
            problems.append(f"{rel}: first paragraph is not the summary (answer-first rule)")
        for other in meta.get("related", []) or []:
            if other not in names:
                problems.append(f"{rel}: related page {other} does not exist")
        reviewed = meta.get("last_reviewed")
        every = meta.get("review_every_days")
        if reviewed and every:
            due = dt.date.fromisoformat(str(reviewed)) + dt.timedelta(days=every)
            if due < today:
                problems.append(f"{rel}: review overdue since {due}")

    for p in problems:
        print("FAIL", p)
    print(f"{len(pages)} pages checked, {len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
