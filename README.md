# Does restructuring docs help search find the answer?

I took six public Shaka Player documentation pages on DRM, networking, and error handling and rebuilt them with a content model and a metadata schema. Then I tested whether a search system could find the right answer to 20 developer questions, before and after.

Shaka Player is Google's open-source web video player. Streaming services use it to play protected video. Its docs are a good test case: real engineering content, written over several years by many contributors, with a long FAQ that collects answers nobody found a home for.

![Before and after results](results/chart.png)

## What I found

Restructuring helped search find the right page. It barely helped search find the exact section. Adding metadata to the search index made section-level results worse.

| Doc set | Right page ranked 1st | Right section ranked 1st | Right section in top 3 |
|---|---|---|---|
| Original pages | 16 of 20 | 14 of 20 | 19 of 20 |
| Restructured pages | 18 of 20 | 15 of 20 | 18 of 20 |
| Restructured + metadata in the index | 18 of 20 | 10 of 20 | 17 of 20 |

Keyword retrieval (BM25), final run. Full results, including the earlier runs, are in [results/](results/).

With 20 questions, a difference of one or two is noise. The page-level gain and the metadata drop are the two results big enough to take seriously.

Three takeaways:

- Structure helps people and machines land on the right page. Splitting the 1,700-word FAQ into troubleshooting pages by product area, and giving every page a task-based title, moved two more questions to the right page.
- The original docs were already strong for keyword search. Developers ask with exact config names and error codes, and those strings were already in the original text. On engineering docs, the identifiers carry a lot of the findability.
- Metadata has to sit where the answer sits. I added each page's title, summary, symptoms, and config keys to the index entry for the page's first section. Search then ranked that intro section first for 13 of 20 questions, and the intro usually didn't hold the specific answer. Page-level metadata finds pages. Section-level answers need section-level metadata.

One question failed in every version: "How can I force hardware-backed DRM so content only plays on secure devices?" The docs say `HW_SECURE_ALL` and "robustness." The question says "hardware-backed" and "secure devices." No structural change closed that vocabulary gap. A writer adding the developer's words to the page would.

## What changed between runs

I ran the test three times and kept every run. Each change is in the git history.

1. First run. Sections had no size limit, and metadata went on every section of a page. The original FAQ has no subheadings, so the whole 1,700-word FAQ counted as one "section" and matched many questions at once. That flattered the original.
2. Second run. I capped sections at 250 words with overlap, the way AI search pipelines chunk documents, and applied it to both doc sets. I also limited metadata to each page's first section and added the page-level measure.
3. Third run. The first two runs showed that several restructured pages broke my own content model: the opening paragraph didn't answer the page's question. A script copied each page's summary in as its first paragraph, applying one rule to all 16 pages with no per-question edits. The validator now enforces it.

The questions never changed. They were committed before any restructuring started (see the first commit).

## How the test works

An automated script ([scripts/run_test.py](scripts/run_test.py)):

1. Splits each doc set into sections at every heading, keeping the heading path with each section
2. Runs each of the 20 questions in [questions.yaml](questions.yaml) through a retriever
3. Checks whether the top results contain the answer, using answer phrases written with each question

Two retrievers ran:

- Keyword: BM25, the ranking method behind most docs-site search and a common first stage in AI search pipelines. The headline results use this one.
- Semantic: averaged spaCy word vectors. Production embedding models weren't available in my test environment, and this stand-in proved too weak to read much into (5 of 20 or fewer sections ranked first in every run). Its numbers are in the results files for completeness.

## What's in the repo

| Path | What it is |
|---|---|
| [original/](original/) | The six Shaka Player pages as published, unchanged |
| [restructured/](restructured/) | The same facts in 16 pages across four content types |
| [schema/metadata-schema.yaml](schema/metadata-schema.yaml) | Required and optional front matter fields |
| [templates/](templates/) | One starter page per content type |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How a writer or engineer adds a page |
| [DECISIONS.md](DECISIONS.md) | Why I chose these content types and fields, and what I left out |
| [scripts/validate.py](scripts/validate.py) | Checks every page against the schema, links, and review dates |
| [scripts/run_test.py](scripts/run_test.py) | The retrieval test |
| [results/](results/) | Summary and per-question results for every run |

## Limits

- 20 questions is a small set. Treat differences of one or two as noise.
- I wrote the questions and did the restructuring, which risks bias. Freezing the questions first limits it. It doesn't remove it.
- The test measures retrieval. It doesn't measure whether an AI model writes a correct answer from what it retrieved.
- Six source pages is one slice of a large docs site. Cross-page linking and navigation matter more at full scale, and this test doesn't capture them.

## Run it yourself

```bash
pip install rank_bm25 pyyaml spacy numpy matplotlib
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_md-3.8.0/en_core_web_md-3.8.0-py3-none-any.whl
python scripts/validate.py
python scripts/run_test.py --out results/my-run
```

## Credits and license

Source pages come from the [Shaka Player](https://github.com/shaka-project/shaka-player) repository (commit `d600553`, December 4, 2026), Apache License 2.0. The restructured pages are a derivative work under the same license. See [NOTICE](NOTICE).

Restructuring turned up two code errors in the source pages, both noted in [DECISIONS.md](DECISIONS.md).
