# Roadmap

Status: active plan  
Date: 30 November 2026

This roadmap is the working order. The eight-week programme you drafted remains the background. Its ideas are mapped onto these phases at the bottom of this file. Do the phases in order. Skip phase 7 only by writing down that the retrieval log did not justify it.

Each phase has an exit test. The test is something you can point at, plus a journal page in your own words. A library that installed cleanly is not an exit.

No phase in this file asks you to type offers out of a PDF.

## At a glance

| Phase | You produce | You stop when |
| --- | --- | --- |
| 0 | A local Ollama that answers with no documents, and a written baseline | You can say what the model did without your pamphlets |
| 1 | Saved page text for one real PDF | You have compared pages with the PDF and know which ones needed OCR |
| 2 | Chunk ids and a manifest for that PDF | You can walk from a chunk id to a page in the viewer |
| 3 | A few similarity comparisons | You can explain one result that matched your expectation and one that did not |
| 4 | Retrieved pages for a fixed list of questions, with no trust in answers yet | You can separate a bad fetch from a bad page extraction |
| 5 | Cited answers, plus one answer with no pages at all | You can show a grounded answer, a refusal, and a baseline hallucination or guess |
| 6 | The stock note in the same index | One answer cites both the note and a pamphlet page |
| 7 | A single retrieval change, if the log asks for it | The same failed questions are judged again |
| 8 | A small evaluation sheet filled by hand | You can classify every miss as extraction, retrieval, generation, or a true gap |
| 9 | A second pamphlet ingested by the same steps | You can explain the whole path without these docs in front of you, then correct yourself from the journal |

## Phase 0 — Local model, no documents

**Intent.** See what a local chat model does when it has never read your pamphlet. That answer is the baseline every later RAG answer is compared with.

**Build.**

- Before anything else, get one real Lidl or Edeka PDF and check whether its pages have a text layer or are flat images. This decides how much of phase 1 is OCR.
- Install Ollama on Mane if it is not already there. Pingpong already uses it: change no setting and pull no model Pingpong depends on, and check that Pingpong still answers afterwards.
- Switch off any cloud, turbo, or remote-model feature the version provides. Write the exact switch you used in the journal.
- Bind it to localhost and Mane’s Tailscale address. Confirm it is not reachable from the public internet.
- Pull one small chat model that can follow instructions in German and English. Record the name.
- Ask one shop question you care about, for example whether a staple is a good buy this week. Save the question and the answer in the journal. There is no PDF in this phase.

**Look at.** Whether the answer invented a price, a week, or a shop fact. It probably will. That invention is the thing RAG is for.

**Exit.** The journal contains the model name, the cloud switch, the localhost check, and the saved baseline answer, plus two or three sentences on why that answer cannot be about your pamphlet.

**Leave for later.** Embeddings, PDFs, Python.

### Local check for this phase

Write the result of each line in the journal.

- The Ollama process accepts a local request.
- Nothing you use is listening for connections from other machines.
- The cloud or remote-model switch is off, in the product’s own words.
- The baseline question was answered while you were not depending on a browser session to a model host.
- You know which downloaded files are the model weights, so a later offline run is a choice you can make on purpose.

Package installs and the model pull are the connected part. Say so in the journal when you do them.

## Phase 1 — One pamphlet becomes text

**Intent.** Learn that the system never “sees” the PDF at question time. It sees the text this phase saves.

**Build.**

- Put one real Lidl or Edeka PDF in `pamphlets/` under the corpus naming rule.
- Fill the document identity, including validity dates or `unknown`.
- Extract every page with PyMuPDF.
- Write the usefulness rule once you have seen the pages, then OCR only the pages that fail it, locally, in German.
- Save `extracted/<document-id>/` as the pipeline describes.

**Look at.** The cover, one dense offer page, and one page that is mostly a picture. Compare the PDF with the text file. Mark missing prices, broken columns, and surviving umlauts.

**Exit.** Page count matches. The three pages are reviewed in the journal. Every page is `text_layer`, `ocr`, or `empty`. You can say, for one page, which method produced it and what the method lost.

**Leave for later.** Embeddings, Chroma, answers.

## Phase 2 — Pages become addressable chunks

**Intent.** Give every page a stable name so a later citation means one file and one page.

**Build.** The chunk records from the pipeline, for this single document. No change to the text.

**Look at.** One chunk id of your choice. Open its text, then open that page in the PDF viewer.

**Exit.** The manifest is complete, the chunk you picked matches the page, and you can explain why this project starts with a page rather than a paragraph.

**Leave for later.** A second chunking strategy. If you are curious, write the curiosity in the journal and keep the index as pages.

## Phase 3 — Embeddings, before you trust search

**Intent.** See a vector as a neighbourhood, using your own pages.

**Build.**

- Pull one Ollama embedding model that handles German. Record the name and the dimension.
- Embed the chunks and store them in local Chroma.
- Choose three chunks: two you consider related, one you consider unrelated. Record the nearest neighbours of the first and the similarity of each pair you compared.
- Ask one short query, such as a single staple food, and record the top pages. Do not generate an answer.

**Look at.** Whether German product wording landed near the page that advertises it. Whether a page full of mixed offers behaved surprisingly.

**Exit.** The journal has the model, the dimension, one comparison that matched your sense of the pages, and one that did not, explained in your own words.

**Leave for later.** A second embedding model. Try one only if this exit is blocked by clearly useless neighbours, and keep the first run recorded.

## Phase 4 — Retrieval, judged alone

**Intent.** Find out whether the right page comes back. Generation would only obscure that.

**Build.** A fixed list of 10 questions about this one pamphlet, written before you look at the hits. Cover: a staple you can see in the PDF, a product you believe is absent, a price question, a date or validity question, and a question aimed at a page you know was OCR’d if any such page exists. Run retrieval with the k you record. Save every run.

**Look at.** For each question: is the supporting page in the hits, is the supporting fact even in `extracted/`, and are the other hits noise.

**Exit.** All 10 runs are saved. The journal counts how many retrieved a relevant page, and it classifies every miss as extraction or retrieval. You have not changed the prompt yet, because there is no answer step in this phase.

**Leave for later.** Keyword search, unless every price and product-name question missed and the extracted text actually contains the words. In that case go to phase 7 for keyword search only, then come back and finish phase 5.

## Phase 5 — Grounded answers

**Intent.** Connect the pages you already retrieved to a local chat model, under the generation rules.

**Build.**

- Record the chat model’s context window as you understand it from the model you installed.
- Generate answers for the same 10 questions from the saved hits.
- Save one baseline with no pages, on a question where the baseline is likely to invent a price.
- Include at least one question whose hits do not contain the answer, and keep the refusal.

**Look at.** Citations against the extracted text. Any price that is not in the cited text. The difference between the baseline and the grounded answer.

**Exit.** Ten run records have answers. At least one answer says the collection does not show the fact. At least one baseline sits beside a grounded answer. You can narrate how a page moved from Chroma into the prompt.

**Leave for later.** More documents. The web page waits until this phase’s exit is true, then it is built as a wrapper (D12).

## Phase 6 — The stock note

**Intent.** Ask a question that needs two sources, without building an inventory system.

**Build.** Write `notes/household-stock.md` in the corpus shape. Ingest it as the single chunk `household-stock-p1`. Ask three questions that refer to what you have or are running low on. Save the runs.

**Look at.** Whether the stock chunk was actually retrieved. Whether the answer cited a pamphlet page for any price. Whether the answer treated “running low” as a shop offer or as your note.

**Exit.** One saved answer cites both the stock note and a pamphlet page. One saved answer admits a gap, either because the item is not in the pamphlet or because the note does not mention it. You can explain why the model cannot know your kitchen unless that chunk was retrieved.

**Leave for later.** Quantities, shopping lists as an application, expiry tracking of your own groceries.

## Phase 7 — One improvement, from the log

**Intent.** Change retrieval only because phase 4 or phase 6 wrote down a repeated miss.

Open at most one of these, and only the one that matches the miss:

| The log says | The one change |
| --- | --- |
| The words or the price are in the extracted text, and semantic search missed them | SQLite FTS5 over the same page chunks, combined by the simple rule in the pipeline |
| The right page is in the hits, but it is so mixed that the answer cannot find the product | A second chunking of that document only, smaller than a page, compared with the page index on the same questions |
| Hits from the wrong shop or the wrong week crowd out the right page, and you now have more than one pamphlet | A metadata filter, with a before and after run |
| OCR text is garbled on the pages that miss | An OCR change on those pages only: language pack, or a page render setting, then re-extract those pages |

**Exit.** The previously failed questions have new run records. The journal says whether the judgement improved, stayed the same, or got worse, and which single setting changed. If nothing in the log matches the table, write “phase 7 skipped” and the reason. That is a valid exit.

**Leave for later.** Rerankers, query rewriting, multi-query retrieval, context compression, and a local judge model. They are a second round, and only after this table has been used once. One of them can be a later phase 7b if a miss still remains and you can name which technique would address that miss.

## Phase 8 — A fixed evaluation

**Intent.** Stop changing the pipeline for a moment and measure it against questions you wrote down.

**Build.** The sheet in [EVALUATION.md](EVALUATION.md). Start with 15 questions once the first pamphlet is ready. Grow toward 40 only after a second pamphlet is in the index and you still want the practice. Fill retrieval judgement and answer judgement by hand.

Include, across the sheet, questions that are answerable from one page, questions that need two documents once you have them, questions where the pamphlets disagree, and questions the collection cannot answer.

**Exit.** Every question on the current sheet has a class for any failure: extraction, retrieval, generation, or true gap. You wrote a short failure note for each miss. You did not change two settings while filling the sheet.

**Leave for later.** Ragas or any automated scorer. If you add one, it runs locally, and it does not override a human mark you disagree with.

## Phase 9 — The loop is repeatable

**Intent.** Prove you can ingest a new pamphlet without a new design, and that you can still explain the system.

**Build.**

- Ingest a second PDF, preferably the other shop or the next week, using the same steps.
- Re-ask three questions from the evaluation sheet.
- Add three questions that compare the two documents or that depend on validity dates.
- Keep a local log of questions and answers.
- Add the small web page if it is not built yet. It wraps the same functions and shows the hit pages.

**Exit.** The second document reached `ready` or an explicit `needs_review` without a change to the constitution. Three old questions have new runs. You can give the ten-point explanation from the architecture doc in your own words, without reading it, and then patch anything you skipped by writing it into the journal.

## Later menu

These stay closed until phase 9, and then only as named experiments.

- compare a framework’s retriever with the Python you wrote, on the same chunks
- a local reranker
- smaller chunks as the default, if phase 7 already showed a gain
- a second subject area, which gets its own corpus note and does not mix into the pamphlet collection

Still closed after that: agents, fine-tuning, knowledge graphs, cloud models, and a hand-built price list.

## Where the eight-week programme went

| Original week | This roadmap |
| --- | --- |
| Week 1, foundations | Phase 0, the glossary when a word shows up, and the baseline answer |
| Week 2, Python | The Python required by phases 1 to 5, learned on these files |
| Week 3, ingestion | Phase 1 |
| Week 4, chunking and embeddings | Phases 2 and 3 |
| Week 5, vector search and keywords | Phase 4, and keyword search only through phase 7 |
| Week 6, full RAG | Phases 5 and 6 |
| Week 7, advanced retrieval | Phase 7, one change, from evidence |
| Week 8, evaluation and a repeatable assistant | Phases 8 and 9 |

The original suggestion of 20 to 30 mixed documents and a 40-question exam is the long-run shape of evaluation, not the starting corpus. Here the starting corpus is one pamphlet, then a second, and the question sheet grows with them.

## Working cycle

For every phase: build the artefact, look at it the way the phase says, write the journal page, then decide whether the exit is true. If it is not, stay. The next phase’s tools will not repair a page you have not read.
