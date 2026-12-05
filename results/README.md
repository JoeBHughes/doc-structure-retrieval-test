# Results

Each folder is one run of `scripts/run_test.py`. The question set never changed between runs.

| Folder | Settings | What changed |
|---|---|---|
| `run1-first-pass/` | `--max-words 0 --meta-scope all` | First run. No section size cap, metadata on every section. |
| `run2-chunk-cap/` | defaults | 250-word section cap on both doc sets, metadata on each page's first section only, page-level measure added |
| `run3-answer-first/` | defaults | Answer-first rule applied to all restructured pages by `scripts/apply_answer_first.py` |

Run 3 is the final result. `chart.png` shows its keyword retrieval numbers.

Files in each folder:

- `summary.md` and `summary.json`: counts per doc set and retriever
- `per_question.json`: the top 3 sections for every question, and whether each was a hit
