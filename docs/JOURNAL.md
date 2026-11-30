# Journal

Fill this in as you build. The headings are the plan. The blank lines are for later, in your own words.

Write after each phase, before you start the next one. Short is enough. A sentence you had to look up and paste does not count. If you cannot fill an answer, that phase is not finished, even when the files exist.

Dates are local dates. Model names are the names Ollama reports, copied exactly.

## Model and machine log

Filled the first time you install something, then updated when one setting changes.

| Item | Value | Date | Note |
| --- | --- | --- | --- |
| Machine, in plain words | | | What you are running on, roughly |
| Ollama version | | | |
| Chat model | | | Phase 0 |
| Chat context window | | | Phase 5, as you are using it |
| Embedding model | | | Phase 3 |
| Embedding dimension | | | Phase 3 |
| OCR tool and German language pack | | | Phase 1 |
| Usefulness rule for a text layer | | | Phase 1, then frozen |
| k | | | Phase 4 |
| Cloud or remote-model switch | | | What you turned off, in Ollama’s own words |
| Path from Mane to Firmino | | | LAN or Tailscale, and the measured request that proved it |
| Pingpong still answering after RAG changes | | | Check after every model pull |
| Where Ollama listens | | | Expected: localhost and the Tailscale address, not the public internet |

When a value changes, add a new row. Leave the old row.

## Phase 0 — Local model, no documents

Date:

Cloud switch, and how you checked it:

Localhost check:

Baseline question:

Baseline answer, or where you saved it:

Why this answer is not about your pamphlet:

## Phase 1 — One pamphlet becomes text

Document id:

PDF path:

Page count in the PDF:

Page count in `extracted/`:

Validity dates, or `unknown`:

Usefulness rule you actually froze:

Pages sent to OCR:

Pages still empty:

Umlaut or ß check — the word on the PDF, and the same word in the text file:

### Three pages, compared by eye

Cover — what matched, what was missing:

A dense offer page — what matched, what was missing:

A page that is mostly a picture — what matched, what was missing:

In your own words: what does the system see at question time, if it does not open this PDF?

## Phase 2 — Chunks

Chunk id you traced:

Did the text match that PDF page:

Why a page is the chunk for this project:

## Phase 3 — Embeddings

Embedding model and dimension:

Two chunks you expected to be near, and what the neighbour list did:

Two chunks you expected to be far, and what the score did:

One result that surprised you, and what you think it means:

A one-line query you tried, and the top pages, with no answer generated:

In your own words: what is an embedding, using one of your own pages as the example?

## Phase 4 — Retrieval only

k used:

| # | Question | Relevant page in the hits? | Rank, or absent | Fact present in extracted text? | Class if missed |
| --- | --- | --- | --- | --- | --- |
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
| 7 | | | | | |
| 8 | | | | | |
| 9 | | | | | |
| 10 | | | | | |

How many of the 10 retrieved a relevant page:

What the misses had in common:

In your own words: what does “nearest page” mean, and what does it not guarantee?

## Phase 5 — Grounded answers

Chat model:

Context window you recorded:

Question you also ran with no pages:

What the baseline did that the grounded answer did not:

Question where the collection does not show the fact, and what the model replied:

A price or date you checked against the cited text — question id, and whether it matched:

A claim the model added that was not in the hits, if any:

In your own words: how did a page get from the index into the answer?

## Phase 6 — Stock note

Stock note updated on:

Question that cited both the stock note and a pamphlet page:

Were both chunk ids actually in the hits:

Question that correctly left a gap:

Did any answer treat your kitchen as if it were a shop offer:

In your own words: why the model does not know what you already have unless the note was retrieved?

## Phase 7 — One change, or a skip

Skip, and the reason — or the single change you made:

Questions you re-ran:

| Question | Before | After | Better, same, or worse |
| --- | --- | --- | --- |
| | | | |
| | | | |

What you will not change next, because this experiment did not test it:

## Phase 8 — Evaluation sheet

Where the sheet is:

How many questions:

Counts by failure class:

- extraction:
- retrieval:
- generation:
- true gap:
- no failure:

The miss you understand best:

The miss you do not understand yet:

Did you change the pipeline while filling the sheet? If yes, the sheet is void and you start it again.

## Phase 9 — Second pamphlet, and the explanation

Second document id:

Did it go through the same steps without a new design:

Three old questions you re-asked, and whether the citations still held:

### Explain it without the docs

Write this in one sitting, without opening the other documents. Then correct it underneath.

1. A pamphlet enters as:
2. At question time the search reads:
3. A page with only a picture becomes searchable when:
4. A chunk in this system is:
5. An embedding is:
6. A question finds pages by:
7. The chat model is allowed to use:
8. A citation is honest when:
9. My stock affects an answer when:
10. I know the pipeline stayed on my machines because:

### Corrections after you looked back

What you skipped or got wrong:

## Failure notes

One block per miss worth remembering. Copy the shape.

### Failure

Date:

Question:

Class: extraction, retrieval, generation, or true gap

What the original page shows:

What the extracted text shows:

What the hits were:

What the answer said:

The earliest broken stage:

The one change to try later, or “none — this is a true gap”:
