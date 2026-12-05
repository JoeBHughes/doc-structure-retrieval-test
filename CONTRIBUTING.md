# Add or change a page

This guide is for anyone adding docs: technical writers, engineers, and support staff. It takes about 15 minutes for a new page.

## 1. Check that the page doesn't exist yet

Search `restructured/` for your config key or error code. If a page covers it, add a section there. Two pages that answer the same question will drift apart.

## 2. Pick the content type

Ask what the reader is trying to do.

| The reader wants to... | Content type | Folder | Title pattern |
|---|---|---|---|
| Understand how something works | concept | `concepts/` | "How X works" |
| Get one thing done | task | `tasks/` | Starts with a verb: "Set license server URLs" |
| Look up a value | reference | `reference/` | Names the data: "DRM robustness values" |
| Fix something that's broken | troubleshooting | `troubleshooting/` | Names the symptom or error area: "Fix DRM and license errors" |

If your content fits two types, it's probably two pages. Link them with `related`.

## 3. Copy the template

Copy the matching file from `templates/` into the folder. Name the file after the title in lowercase with hyphens, for example `set-license-server-urls.md`.

## 4. Fill in the front matter

Every field is defined in `schema/metadata-schema.yaml`. The ones people get wrong:

- `summary`: one sentence that answers the page's main question. Write it so a developer could stop reading after it. Don't start with "This page describes."
- `owner`: a team or role, never your own name.
- `symptoms` (troubleshooting only): how a developer would describe the problem before they know the cause. Pull wording from support tickets or issue titles when you can.
- `config_keys` and `error_codes`: every identifier the page explains. Developers search with these.

## 5. Write the page

- Paste the summary in as the first paragraph under the title. The validator checks this.
- Give each section a heading that answers or names a question. "Require hardware security for Widevine" beats "Advanced options."
- Start each section with the answer, then the detail, then the code.
- Put lists of values in a table.
- Keep each section under 250 words. Longer sections get split by search tools in places you don't control.

## 6. Run the validator

```bash
python scripts/validate.py
```

It fails if a required field is missing, a value isn't on the allowed list, a `related` page doesn't exist, the first paragraph isn't the summary, or the review date has passed. Fix every failure before you open a pull request.

## 7. Ask for review

Ask the page owner listed in the front matter. For a new page, ask the owner of the closest `related` page.

## When you change an existing page

Update `last_reviewed` only after you check the whole page.
