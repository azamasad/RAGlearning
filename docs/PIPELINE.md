# Pipeline

Status: steps 1 to 5 and the stock note are built. Keyword search (step 6) is not, until a recorded miss asks for it.  
Date: 30 November 2026

This is the contract for the later implementation. It names the steps, the records, and the checks. It does not choose model names or numeric thresholds. Those are written into [JOURNAL.md](JOURNAL.md) the first time a phase needs them, under decision D14.

Read [ARCHITECTURE.md](ARCHITECTURE.md) for the reason the steps are split. Read [CORPUS.md](CORPUS.md) for file names and the stock note.

## Records

Four records exist before any database does. They are files you can open.

### Document record

One per PDF or per stock note. Fields are the table in the corpus doc, saved beside the extracted pages.

### Page record

One per PDF page.

| Field | Required | Notes |
| --- | --- | --- |
| `document_id` | yes | |
| `page_number` | yes | Starts at 1, matching the PDF viewer |
| `text` | yes | May be an empty string only when `extraction_method` is `empty` |
| `char_count` | yes | Count of the saved text |
| `extraction_method` | yes | `text_layer`, `ocr`, or `empty` |
| `ocr_languages` | when OCR ran | Default `deu` |
| `source_path` | yes | The PDF path |

Saved location: `extracted/<document-id>/p<page-number>.txt` plus `extracted/<document-id>/document.json` and `extracted/<document-id>/pages.json`.

The text file is the body. The JSON is the metadata. Either can be read without Chroma.

### Chunk record

Until phase 7 changes it, the chunk record is the page record plus:

| Field | Value |
| --- | --- |
| `chunk_id` | `<document-id>-p<page-number>` |
| `source_type` | `pamphlet` or `stock_note` |
| `store`, `title`, `valid_from`, `valid_to` | copied from the document record |

The stock note is chunk `household-stock-p1`.

### Run record

One per question attempt.

| Field | Notes |
| --- | --- |
| `asked_at` | Local time |
| `question` | The words you asked |
| `embedding_model` | The model that embedded the question |
| `k` | How many chunks were requested |
| `hits` | Ordered chunk ids, scores, store, page |
| `dropped_for_context` | Chunk ids removed because the prompt would not fit, or an empty list |
| `generation` | `skipped` or the chat model name |
| `answer` | Empty when generation was skipped |
| `citations` | Document ids and pages the answer used |
| `baseline_without_context` | Optional. The answer the same chat model gave with no pages |

Location: `logs/questions/<timestamp>.json`, plus a short human note in the journal when you learned something.

## Step 1 — Extract

Input: one PDF path and its document identity.  
Output: a page record and a text file for every page.

1. Open the PDF locally with PyMuPDF.
2. For each page, read the text layer in the viewer’s page order.
3. Apply the usefulness rule from the journal.
4. When the rule says the text layer is unusable, run local OCR on that page in German and save the OCR text instead.
5. When OCR still yields nothing the rule would accept, save an empty page with method `empty`.
6. Write the files. Leave the PDF unchanged.

Checks before the document may be called ready:

- Page count in `pages.json` equals the PDF page count.
- At least three pages, including the cover and one offer page, have been compared by eye to the PDF. The journal says what matched and what was missing.
- A word with an umlaut or ß survived in the saved text.
- Every `ocr` page is listed, so you know which citations rest on OCR.
- Every `empty` page is listed.

The usefulness rule is written after you see the first file, then treated as frozen. A starting point to consider, and to accept or rewrite in the journal: a page is unusable when it has no letters and no digits. A page of prices is an offer, so it stays as the text layer. Do not OCR a page whose text layer already contains the offers. When the words are present but a glance shows they are not the words on the page, that page fails the rule too.

## Step 2 — Chunk

Input: the page records of one ready document, or the stock note.  
Output: chunk records, one per page, one for the stock note.

1. Copy metadata from the document record onto each page.
2. Set `chunk_id`.
3. Write `extracted/<document-id>/chunks.json`.

Checks:

- Every page has exactly one chunk.
- The chunk text equals the page text.
- You can open a chunk id, read the shop and the page, and find that page in the PDF.

No splitting, no overlap, and no heading detection in this step.

## Step 3 — Embed and store

Input: chunk records, and a chosen Ollama embedding model.  
Output: a local Chroma collection containing those chunks.

1. Confirm the model name and its vector dimension. Write both in the journal the first time.
2. Send each chunk’s text to Ollama’s local embedding endpoint. Send the stock note the same way.
3. Upsert into a persistent Chroma collection under `indexes/chroma/`, storing the text and the metadata fields listed in the architecture doc.
4. Store `embedding_model` with the chunk. A collection is valid for one embedding model only. A different model means a new collection and a full re-embed of every ready document.

Checks:

- The number of vectors for a document equals its number of chunks.
- A vector’s dimension matches the journal.
- Pick two chunks you understand, one close in meaning and one distant. Ask the store for neighbours of the close one and record whether the ranking matches your expectation. This is the phase 3 experiment, saved before you trust question answering.
- Chroma was opened as a local persistent client. It was not started as a server.

Re-ingest of one document deletes that document’s chunk ids from the collection and inserts the new ones. It does not rebuild unrelated documents.

## Step 4 — Retrieve

Input: a question string and a k.  
Output: an ordered list of chunks, saved as a run record with `generation` set to `skipped`.

1. Embed the question with the same model the collection used.
2. Request k nearest chunks.
3. Save the run record, including scores and metadata.
4. Print or display the chunk id, shop, page, score, and the first lines of the text.

Checks, done by you:

- For each question in the current set, mark whether a page that actually contains the answer is inside the k hits.
- If it is missing, note whether the fact exists in `extracted/`. That single note separates extraction failure from retrieval failure.
- Do this for the first pamphlet’s questions before any answer is treated as a result. The roadmap sets the count.

Optional metadata filter, switched off until decision D11’s revisit condition is true: restrict by `store`, or by validity overlapping a date you name. When you switch it on, save one run without the filter and one with it.

## Step 5 — Generate

Input: a run record whose hits you are willing to show the model.  
Output: the same run record with the chat model name, the answer, and the citations filled in.

1. Build the prompt from the generation rules in the architecture doc and from the hit texts, in rank order.
2. If the prompt exceeds the context window recorded in the journal (8192 tokens on Mane while Pingpong’s global setting stands, D17), drop hits from the end of the list until it fits, and list them in `dropped_for_context`. Count the prompt size yourself. Ollama cuts an over-long prompt without warning.
3. Call local Ollama. Save the answer.
4. For the first run of a question, also save `baseline_without_context`.

Checks:

- Every price and date in the answer appears in a cited hit’s saved text.
- A claim with no supporting hit is a generation failure, even if some other page in the corpus contains the fact.
- If the hits lack the fact, the answer says the collection does not show it.
- If you asked about stock, `household-stock-p1` is among the hits that entered the prompt. If it is not, the answer is not yet a stock-aware answer. Fix retrieval, or ask in a way that names the stock note, and record which you did.

## Step 6 — Keyword search, only after a miss

This step is unimplemented until the journal quotes questions where the right page exists in `extracted/` and semantic retrieval did not return it, and the missing clue is a word, a brand, or a price.

When that note exists:

1. Index the same chunk text in a local SQLite FTS5 file at `indexes/keyword/chunks.sqlite`.
2. Run the failed questions as keyword queries.
3. Save those hits beside the semantic hits.
4. Combine the two lists with a rule simple enough to explain, written in the journal before you accept it. A sufficient first rule is: take the unique chunks from both top-k lists, keep semantic order, and append keyword-only hits at the end.
5. Compare the combined list with the semantic list on the same questions. Keep the combination only if the retrieval judgements improve on the questions that motivated the step.

No weights, no reranker, and no second index of smaller chunks in the same experiment.

## Re-index rules

| What changed | What to rerun |
| --- | --- |
| A new PDF | Steps 1 to 3 for that file only |
| A replaced PDF with the same document id | Steps 1 to 3 for that file, after deleting its previous chunk ids |
| The stock note | Steps 2 and 3 for `household-stock` |
| The usefulness rule or the OCR tool | Step 1 onward for every document, because the text may change |
| The embedding model | Step 3 for every document, into a new collection |
| The chat model | Nothing in the index. New answers only |
| The chunking rule, in phase 7 | Steps 2 and 3 for every document |

Page text that was not regenerated stays as the evidence of the previous extraction until the new files are written. Compare a page when a regeneration changes a price you had already checked.

## Question log habit

During phases 4 and 5, every question you care about is a run record. A question asked only in a chat window, with nothing saved, does not count toward an exit test.

The minimum set for the first pamphlet is the one in phase 4 of the roadmap. The judged set, with expected evidence, is the one in [EVALUATION.md](EVALUATION.md), and it waits until at least one pamphlet is `ready`.
