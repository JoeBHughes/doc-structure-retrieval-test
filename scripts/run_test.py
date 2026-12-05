"""Retrieval test: does restructuring docs help a retriever find the right answer?

An automated script (this file) splits each doc set into sections, runs every
question in questions.yaml through two retrievers, and checks whether the
section that holds the answer comes back in the top 1 and top 3 results.

Retrievers:
  keyword  - BM25, the ranking method behind most docs-site search boxes
  semantic - spaCy en_core_web_md word vectors with cosine similarity. This is
             a simple stand-in for the embedding models AI assistants use.
             Production embedding models are much stronger.

Runs:
  original                - the six Shaka Player pages as published
  restructured            - the same facts, restructured, body text only
  restructured+metadata   - restructured, with front matter fields
                            (title, summary, symptoms, config keys, error
                            codes) added to each section's index text

Section size:
  Sections longer than --max-words are split into overlapping windows, each
  starting with the heading path. AI search pipelines cap chunk size the same
  way. Use --max-words 0 to turn this off (the first run did).

Metadata scope:
  --meta-scope first  adds a page's front matter to its first section only
  --meta-scope all    adds it to every section (the first run did this)

Usage:
  python scripts/run_test.py --out results/run2   # full run
  python scripts/run_test.py --check              # only confirms every gold
                                                  # answer exists in each set
  First run settings: --max-words 0 --meta-scope all
"""

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
TOP_K = 3
MAX_WORDS = 250
OVERLAP = 50
META_SCOPE = "first"


def load_questions():
    return yaml.safe_load((ROOT / "questions.yaml").read_text())


def split_front_matter(text):
    if text.startswith("---\n"):
        end = text.index("\n---\n", 4)
        return yaml.safe_load(text[4:end]) or {}, text[end + 5:]
    return {}, text


def chunk_markdown(path):
    """Split a page into sections at each heading, outside code fences.

    Each section keeps its heading path (page title > section heading) so the
    same splitting rule applies to both doc sets.
    """
    meta, body = split_front_matter(path.read_text())
    chunks, stack, buf, in_fence = [], [], [], False

    def flush():
        text = "\n".join(buf).strip()
        if not (text or stack):
            return
        heading_path = " > ".join(h for _, h in stack)
        words = text.split(" ")
        if MAX_WORDS and len(text.split()) > MAX_WORDS:
            # Split on spaces only, so line breaks inside code survive.
            windows, start = [], 0
            while start < len(words):
                windows.append(" ".join(words[start:start + MAX_WORDS]))
                if start + MAX_WORDS >= len(words):
                    break
                start += MAX_WORDS - OVERLAP
        else:
            windows = [text]
        for n, win in enumerate(windows):
            label = heading_path + (f" (part {n + 1})" if len(windows) > 1 else "")
            chunks.append({
                "page": path.name,
                "heading": label,
                "body": (heading_path + "\n" + win).strip(),
                "meta": meta,
            })

    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            buf = []
            level = len(m.group(1))
            stack = [(lv, h) for lv, h in stack if lv < level]
            stack.append((level, m.group(2).strip()))
        else:
            buf.append(line)
    flush()
    return [c for c in chunks if len(c["body"].split()) > 3]


def meta_text(meta):
    parts = []
    for key in ("title", "summary", "symptoms", "config_keys", "error_codes",
                "key_systems"):
        val = meta.get(key)
        if isinstance(val, list):
            parts.append(" ".join(str(v) for v in val))
        elif val:
            parts.append(str(val))
    return "\n".join(parts)


def load_corpus(folder, with_meta):
    chunks = []
    for path in sorted((ROOT / folder).rglob("*.md")):
        for n, c in enumerate(chunk_markdown(path)):
            add_meta = with_meta and (META_SCOPE == "all" or n == 0)
            c["index_text"] = (meta_text(c["meta"]) + "\n" + c["body"]
                               if add_meta else c["body"])
            chunks.append(c)
    return chunks


def is_hit(chunk_body, gold):
    low = chunk_body.lower()
    return any(all(p.lower() in low for p in phrase_set) for phrase_set in gold)


def tokenize(text):
    return re.findall(r"[a-z0-9_]+", text.lower())


class KeywordRetriever:
    def __init__(self, chunks):
        from rank_bm25 import BM25Okapi
        self.bm25 = BM25Okapi([tokenize(c["index_text"]) for c in chunks])

    def rank(self, question):
        scores = self.bm25.get_scores(tokenize(question))
        return sorted(range(len(scores)), key=lambda i: -scores[i])


class SemanticRetriever:
    nlp = None

    def __init__(self, chunks):
        import spacy
        if SemanticRetriever.nlp is None:
            SemanticRetriever.nlp = spacy.load("en_core_web_md")
        self.vecs = [self._vec(c["index_text"]) for c in chunks]

    def _vec(self, text):
        import numpy as np
        v = self.nlp(text).vector
        n = np.linalg.norm(v)
        return v / n if n else v

    def rank(self, question):
        q = self._vec(question)
        scores = [float(q @ v) for v in self.vecs]
        return sorted(range(len(scores)), key=lambda i: -scores[i])


RUNS = [
    ("original", "original", False),
    ("restructured", "restructured", False),
    ("restructured+metadata", "restructured", True),
]
RETRIEVERS = [("keyword", KeywordRetriever), ("semantic", SemanticRetriever)]


def check(questions):
    ok = True
    for folder in ("original", "restructured"):
        chunks = load_corpus(folder, False)
        if not chunks:
            print(f"{folder}: no pages yet")
            continue
        for q in questions:
            if not any(is_hit(c["body"], q["gold"]) for c in chunks):
                print(f"{folder}: {q['id']} has no section containing its answer")
                ok = False
        print(f"{folder}: {len(chunks)} sections checked")
    return ok


def run(questions):
    summary, detail = [], []
    for run_name, folder, with_meta in RUNS:
        chunks = load_corpus(folder, with_meta)
        for r_name, r_cls in RETRIEVERS:
            retriever = r_cls(chunks)
            top1 = top3 = page1 = 0
            answer_pages = {}
            for q in questions:
                answer_pages[q["id"]] = {c["page"] for c in chunks
                                         if is_hit(c["body"], q["gold"])}
            for q in questions:
                ranked = retriever.rank(q["question"])
                hits = [is_hit(chunks[i]["body"], q["gold"]) for i in ranked[:TOP_K]]
                page_hit = chunks[ranked[0]]["page"] in answer_pages[q["id"]]
                top1 += hits[0]
                top3 += any(hits)
                page1 += page_hit
                detail.append({
                    "run": run_name, "retriever": r_name, "id": q["id"],
                    "top1_hit": hits[0], "top3_hit": any(hits),
                    "page1_hit": page_hit,
                    "top3": [f'{chunks[i]["page"]} :: {chunks[i]["heading"]}'
                             for i in ranked[:TOP_K]],
                })
            summary.append({"run": run_name, "retriever": r_name,
                            "sections": len(chunks), "questions": len(questions),
                            "top1": top1, "top3": top3, "page1": page1})
    return summary, detail


def main():
    global MAX_WORDS, META_SCOPE
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--max-words", type=int, default=MAX_WORDS)
    ap.add_argument("--meta-scope", choices=["first", "all"], default=META_SCOPE)
    ap.add_argument("--out", default="results/latest")
    args = ap.parse_args()
    MAX_WORDS, META_SCOPE = args.max_words, args.meta_scope
    questions = load_questions()
    if not check(questions):
        sys.exit(1)
    if args.check:
        return
    summary, detail = run(questions)
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    (out / "per_question.json").write_text(json.dumps(detail, indent=2))
    n = len(questions)
    lines = ["| Doc set | Retriever | Sections | Right page ranked 1st | Right section ranked 1st | Right section in top 3 |",
             "|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(f'| {s["run"]} | {s["retriever"]} | {s["sections"]} | '
                     f'{s["page1"]} of {n} | {s["top1"]} of {n} | {s["top3"]} of {n} |')
    table = "\n".join(lines)
    (out / "summary.md").write_text(table + "\n")
    print(table)


if __name__ == "__main__":
    main()
