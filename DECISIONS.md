# Design decisions

This file records what I chose, why, and what I left out. A docs team inheriting this structure should be able to disagree with a specific decision without reverse-engineering it.

## Four content types

I used concept, task, reference, and troubleshooting.

- **Concept** explains how something works. A reader comes to understand.
- **Task** walks through one goal. Titles start with a verb ("Set license server URLs").
- **Reference** holds lookup data, mostly tables. Readers scan it.
- **Troubleshooting** starts from a symptom or error code. Titles name the symptom.

Why these four: each matches a different reader intent, and each intent needs a different page shape. They also map cleanly to DITA's core types, so a team already trained on structured authoring has nothing new to learn.

What I left out:

- No FAQ type. A FAQ is a list of answers without a home. The original FAQ had 20 entries. Every one fit a troubleshooting or reference page once I grouped them by product area.
- No tutorial type. The original license-server-auth page was a tutorial. Its steps became sections of one task page, because developers return to look up one auth method, and a narrative forces them to read past the others.
- No release-note or changelog type. Out of scope for six pages.

## Metadata fields

Required on every page: title, content type, summary, product area, audience, owner, last reviewed date, review interval, and source pages.

- `summary` is one sentence that answers the page's question. It doubles as the page's first paragraph (the answer-first rule) and as the description search engines and AI tools show.
- `owner` is a role or team, never a person. People change teams. Ownership shouldn't break when they do.
- `review_every_days` is 90 for troubleshooting and 180 for everything else. Troubleshooting goes stale faster, because it tracks browser and platform behavior.
- `source_pages` keeps traceability to the original content, which matters during any migration.

Required on troubleshooting pages only: `symptoms`, written the way a developer would describe the problem.

Optional: `config_keys`, `error_codes`, `key_systems`, and `related`. These are the identifiers developers search with.

What I left out:

- No free-form tags. They drift into synonyms and typos within months. Every list field has either an allowed list or a clear rule.
- No product version field. Shaka Player docs live in the repo next to the code, so the version is the branch. A docs site not tied to a repo would need one.
- No difficulty or skill-level field. Nobody filters engineering docs by it.

## Rules for restructuring

- No new facts. Every statement in the restructured pages comes from the original pages. The exceptions are spelled-out acronyms (EME, CENC) and two code fixes, listed below.
- Keep every fact, including old ones, and flag stale content in place. The Clear Key page still says that in April 2016 only Chrome and Firefox supported it. Deleting it is a content decision. The project's maintainers should make it.
- Merge duplicates. CORS and mixed-content guidance appeared in both the FAQ and the networking page. It now lives once, in the network troubleshooting page.

## Code errors found during restructuring

- license-server-auth.md declares `const authToken = null` and later assigns a new value to it. That throws a TypeError in JavaScript. The restructured page uses `let`.
- errors.md calls `player.addEventListener('load'() => {`, which is a syntax error. The restructured page uses `player.addEventListener('load', () => {`.

A docs pipeline that ran code samples through a linter would have caught both.

## What I learned from the test

- Page-level metadata helped retrieval find the right page and hurt it at the section level. In a full system, I would attach symptoms and config keys to the section that answers them.
- The answer-first rule only works if something checks it. In my own first drafts, several pages opened with background where the answer should be. The validator now fails any page whose first paragraph isn't its summary.
- Vocabulary gaps don't close with structure. The one question no version answered used words the docs never use. A `symptoms` field at the section level, filled in from real support tickets or search logs, is the fix I would test next.
