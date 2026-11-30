# Corpus

Status: planned  
Date: 30 November 2026

The collection is one subject: supermarket offers you keep as local PDFs, plus one household stock note. A question is answered from this folder and from nowhere else.

## What goes in

| Material | Role | Who creates it |
| --- | --- | --- |
| A shop pamphlet PDF | The offers for one shop and one validity period | You save the file the shop already gave you |
| The household stock note | What you have, what is running low, what you do not want | You write and update this note |
| Nothing fetched at question time | Live web pages, shop websites, and online converters are outside the corpus | — |

A pamphlet may contain a text layer, scanned pages, product photos, prices drawn as graphics, and multi-column layouts. That mix is expected. It is the reason ingestion records a method per page.

Start with one PDF. Add a second shop or a second week only after phase 5 of the roadmap passes for the first file. A useful learning collection is a handful of pamphlets, on the order of two shops across a few weeks, not a large archive.

## What you record about a file

You record identity. You do not record the offers.

For each PDF, the document record holds:

| Field | Meaning | Example shape |
| --- | --- | --- |
| `document_id` | Stable id, used in chunk ids and citations | `lidl-2026-w48` |
| `source_type` | Always `pamphlet` for these files | `pamphlet` |
| `store` | Shop name in lowercase | `lidl`, `edeka` |
| `title` | Human title | `Lidl weekly pamphlet` |
| `valid_from` | First day the pamphlet states, or `unknown` | `2026-11-24` |
| `valid_to` | Last day the pamphlet states, or `unknown` | `2026-11-29` |
| `language` | Language of the pamphlet | `de` |
| `source_path` | Local path of the unchanged PDF | `pamphlets/lidl-2026-w48.pdf` |
| `added_on` | The day you ingested it | `2026-11-30` |
| `status` | `pending`, `ready`, or `needs_review` | `ready` |

Take `valid_from` and `valid_to` from the cover or the page that states the period, once extraction shows those words. If extraction does not show them, set `unknown` and look at the cover yourself to fill the two date fields. Writing those two dates is document identity. Writing “milk, 0.89” into a spreadsheet is transcription, and it is out of bounds.

If you cannot tell the shop from the file, set `store` from the cover before ingestion. A file with `store` unknown is not ready to search.

## File names

```
pamphlets/<store>-<year>-w<week>.pdf
pamphlets/<store>-<year>-<month>.pdf
```

Examples: `pamphlets/lidl-2026-w48.pdf`, `pamphlets/edeka-2026-11.pdf`.

The document id matches the file stem. If the period is unclear, use `pamphlets/<store>-<year>-<month>-<day>-undated.pdf` and keep the validity fields as `unknown` until you confirm them.

Replace a file only when it is a better copy of the same pamphlet. A new week is a new document id. Old pamphlets stay in the index so you can ask what changed, unless you deliberately remove that document and rebuild its chunks out of the index.

## The stock note

Path: `notes/household-stock.md`.

It is ordinary Markdown with a date and three lists. Keep product names in the language you will use when you ask.

```markdown
# Household stock

Updated: 2026-11-30

## Have enough
- Milch
- Reis

## Running low
- Kaffee
- Butter

## Do not buy
- energy drinks

## Notes
Two people. Prefer the cheaper of two equivalent staples.
Mention dietary limits here in a sentence.
```

Document identity for the note:

| Field | Value |
| --- | --- |
| `document_id` | `household-stock` |
| `source_type` | `stock_note` |
| `store` | `household` |
| `page_number` | `1` |
| `valid_from`, `valid_to` | the `Updated` date, and `unknown` for the end, until you decide a review date |
| `extraction_method` | `text_layer` |

Edit the note in place when your kitchen changes, then re-ingest that one document. The note is one chunk until it grows past a couple of pages. Quantities, barcodes, and purchase history are a future decision, not part of this file.

A recommendation question is then a normal question, for example: “I am running low. Which of those items show up in this week’s pamphlets, and at what price?” The answer is valid when both the stock note and the offer pages were retrieved and cited.

## Language and characters

Pamphlets in this project are German. Extraction must keep ä, ö, ü, and ß. Phase 1 includes a direct check: pick a word on the PDF that uses one of those characters and find the same word in the saved page text.

Questions may be German or English. Product names in answers stay as printed when translating them would point at a different item.

OCR, when it runs, uses the German language data. A page that is bilingual can add the English pack beside German. Record the language argument on that page if you depart from German-only.

## What to expect from these PDFs

These are properties of the material, not bugs in the plan.

- Multi-column pages often extract in an order a person would not read. The words can still be present. Retrieval may work while the saved paragraph reads strangely. Judge “is the fact present?” before you judge “is the paragraph elegant?”.
- A price printed inside a picture has no text layer. That page depends on OCR. OCR will sometimes miss a digit. The three-step check is the protection.
- One page advertises many products. A page chunk that matches “milk” may also be full of unrelated offers. That is acceptable at the start. It is also the observation that would later justify smaller chunks.
- The same staple can appear at two shops at two prices. Both pages are evidence. The answer reports both.
- A pamphlet expires. Metadata carries the period so later, once two periods are indexed, a question can prefer the current one. Until the dates are known, the answer says the period is unknown.
- Decorative text, slogans, and tiny footnotes may dominate a page. If they crowd out the offer you care about, write that question into the retrieval log. It is evidence for phase 7, not a reason to re-type the page.

## What stays out of the collection

- research papers, articles, and unrelated notes, until this loop is finished and a new decision adds a second subject
- a live URL as a source the answerer is allowed to open
- automated scraping of shop sites. A leaflet page you saved yourself (Print to PDF, or saved HTML) is allowed as a second source type, and is worth ingesting beside a flat PDF of the same pamphlet to compare extraction quality
- a second copy of the same offers in a spreadsheet
- pages you retyped because OCR looked imperfect

## Readiness

A document is `ready` when every page has saved text or an explicit `empty` mark after OCR, the shop is known, and a spot check of at least three pages against the PDF has been written in the journal. Pages that stayed empty keep the document in `needs_review`, and questions are asked with that limitation visible in the log.

The first evaluation set in [EVALUATION.md](EVALUATION.md) is written from pamphlets that are `ready`, so you never mark a question wrong when the real fault is a page you already knew was empty.
