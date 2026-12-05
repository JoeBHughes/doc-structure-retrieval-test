"""Apply the answer-first rule to every restructured page.

The content model says a page's first paragraph must answer the page's main
question. The front matter summary already does that, so this automated script
copies the summary in as the first paragraph under the page title, if it isn't
there already. It applies the same rule to every page, with no per-question edits.

Usage: python scripts/apply_answer_first.py
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def main():
    changed = 0
    for page in sorted((ROOT / "restructured").rglob("*.md")):
        text = page.read_text()
        end = text.index("\n---\n", 4)
        meta = yaml.safe_load(text[4:end])
        head, body = text[:end + 5], text[end + 5:]
        lines = body.lstrip("\n").split("\n")
        title, rest = lines[0], "\n".join(lines[1:]).lstrip("\n")
        summary = meta["summary"].strip()
        if rest.startswith(summary):
            continue
        page.write_text(f"{head}\n{title}\n\n{summary}\n\n{rest}")
        changed += 1
    print(f"{changed} pages updated")


if __name__ == "__main__":
    main()
