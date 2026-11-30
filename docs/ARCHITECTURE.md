# Architecture

Status: planned, not built  
Date: 30 November 2026

This is the shape of the system. It is detailed so implementation does not have to invent a second design. Exact model names and numeric thresholds are filled in the journal when the machine and the first PDF are in front of you. See [DECISIONS.md](DECISIONS.md) D14.

## The system in one pass

You put a pamphlet PDF on disk. Python reads each page. Pages with a real text layer keep that text. Pages that are pictures, or whose text layer is unusable, go through local OCR. Each page is saved as plain text with a stable id. Ollama turns each page into an embedding, and Chroma stores those vectors with the shop, the dates, the file, and the page number. A question is embedded with the same model. Chroma returns the nearest pages. Those pages, and no other knowledge, are placed in a prompt. Ollama writes an answer that cites the file and the page, or says the pages do not contain the answer.

The household stock note is a second, short document on the same path. It is not parsed out of the flyer.

```mermaid
flowchart TD
  pdf[Pamphlet PDF on disk]
  note[Household stock note]
  extract[PyMuPDF text layer]
  ocr[Local OCR for weak pages]
  pages[Saved page text plus metadata]
  embed[Ollama embeddings]
  chroma[Local Chroma index]
  question[Your question]
  retrieve[Nearest pages]
  prompt[Prompt built only from those pages]
  answer[Ollama answer with file and page]
  pdf --> extract
  extract --> ocr
  extract --> pages
  ocr --> pages
  note --> pages
  pages --> embed --> chroma
  question --> embed
  chroma --> retrieve --> prompt --> answer
```

## What you are building toward being able to say

This is the explanation the finished system should support. The blanks are filled from the journal with the real model names and the real first pamphlet.

1. A pamphlet is a local PDF. Search never opens the PDF at question time. Search reads the page text we saved when we ingested it.
2. Some pages already contain text. Some only contain pictures of text. OCR is how a picture becomes words we can index. The page record says which method we used.
3. We embed one page at a time because a citation in this project is a page, and because we want to see that unit work before we cut pages into smaller pieces.
4. An embedding is a list of numbers for that page. Pages about similar things land nearer each other than pages about unrelated things. The embedding model is the one recorded in the journal. It has a fixed dimension.
5. The question is turned into the same kind of list, and the vector store returns the nearest k pages. Nearest means similar in that embedding space. It does not mean “the true answer”.
6. The chat model sees the instructions, the question, and those pages. It does not see the rest of the pamphlet unless those pages were retrieved.
7. A price in the answer is trustworthy only when I can find that price in the extracted text of a cited page, and that text matches the original PDF.
8. The model can still write a smooth sentence that the pages do not support. That is why we keep the retrieved pages and check them.
9. My stock influences the answer only when the stock note is among the retrieved documents.
10. The index stays on Mane. The MacBook only connects over Tailscale. Ollama listens on localhost and the tailnet. Chroma and SQLite are files on Mane. OCR is a local program on Mane. Firmino, when switched on, only receives the prompt for the answer.

## Layers

| Layer | Component | Responsibility |
| --- | --- | --- |
| 1. Source | Local files | Pamphlet PDFs and the stock note. Originals are kept unchanged. |
| 2. Ingestion | Python, PyMuPDF, local OCR | Turn each page into text and record how the text was obtained. |
| 3. Processing | Python | Give every page an id, attach metadata, and write a manifest. The first chunking rule is: one page, one chunk. |
| 4. Embeddings | Ollama | Turn chunk text into vectors with one recorded embedding model. |
| 5. Storage | Chroma, and later SQLite FTS5 | Persist vectors and metadata. Add keyword search only after a recorded semantic miss. |
| 6. Retrieval | Python | Embed the question, take the top k chunks, show them, and only then allow generation. |
| 7. Generation | Ollama | Write an answer from the retrieved chunks, with citations and an explicit gap when the chunks are insufficient. |

A notebook is the workbench through the early phases. A repeatable script replaces the notebook once the same steps must run on a second PDF. A small web page served from Mane is a thin front on ingestion, layer 6 and layer 7, built after phase 5 (D12). It returns from an upload at once, runs the work in the background, and always shows the retrieved pages above the answer.

## The path of one PDF

1. The file is copied into the local pamphlet folder and named as in [CORPUS.md](CORPUS.md). It is not committed to git.
2. A document record is created: id, shop, title, validity dates if known, language, path, status.
3. PyMuPDF opens the file and returns the text of each page, in page order.
4. Each page is judged by the written usefulness rule from the journal. Weak pages are OCR’d locally in German. The OCR text replaces the weak text layer for that page only.
5. The page text is written to disk, one file per page, so you can open it without a database.
6. A chunk record is written. At this stage the chunk is the page.
7. The embedding model embeds the chunk text. The vector, the text, and the metadata are upserted into the local Chroma collection.
8. The document status becomes ready for search. If any page is still empty after OCR, the document stays in needs-review and those page numbers are listed in the journal.

Re-running ingestion on a changed PDF extracts it again, writes the new page text, and replaces that document’s chunks in the index. Other documents stay as they are.

## The path of one question

1. The question is saved to the local question log before it is answered.
2. The same embedding model embeds the question.
3. Chroma returns k chunks and their metadata. k is the value in the journal.
4. The run saves the chunk ids, page numbers, shops, and similarity scores. This artefact is the retrieval result. You can inspect it with no answer generated.
5. If you have marked retrieval as acceptable for that question, the chunks are assembled into a prompt under the generation rules below.
6. If the assembled pages are too long for the chat model’s context window, k is reduced from the bottom of the ranking, the dropped chunk ids are written into the log, and the prompt uses only what was kept. A page is never dropped silently.
7. Ollama returns an answer. The log stores the model name, the chunk ids that were in the prompt, the answer, and the citations.
8. You judge the answer against the extracted text, then against the PDF if the text itself looks suspicious.

The first time a question is asked, also run it once with no retrieved pages and save that baseline beside the grounded answer. The gap between the two is the concrete reason this architecture exists.

## Generation rules

These rules are the contract for the prompt. Implementation must put them in the system instructions in plain language.

- Use only the retrieved pages and the retrieved stock note.
- Every factual claim about an offer carries the document id and the page number.
- Copy prices, dates, quantities, and product names from the pages.
- If two pages disagree, report both claims and cite both. Do not pick a winner and do not average a price.
- If the pages do not contain the fact, say that the collection does not show it. Leave the gap empty rather than filling it from general knowledge.
- Shop-level facts and household-level facts stay distinct. The stock note describes the household. The pamphlet describes the shop for the dates on that document.
- Prefer the validity dates stored in metadata when saying whether an offer is current. If the dates are unknown, say they are unknown.
- Answer in the language of the question. Keep product names as printed when a translation would make them ambiguous.

## Why the pieces are separate

**Extraction is separate from indexing.** You need to read the page text the search will see. If that file is wrong, a better model will only phrase the wrong text more fluently.

**Embedding is separate from chat.** The embedding model places text in a space. The chat model writes sentences. They can be changed independently, and a change of embedding model means the index is rebuilt. A change of chat model does not.

**Retrieval is separate from generation.** A bad page in the prompt gives the chat model no honest way to cite the right offer. A good page in the prompt can still be ignored or over-claimed. Those are different repairs. The saved retrieval result is what makes the difference visible.

**The original PDF is separate from the index.** The PDF is the evidence you check. The index is a derived view. Rebuilding the index is always allowed. Editing the PDF in place is not; a new edition is a new file or a deliberate replacement that is re-ingested.

## What lives on disk

Planned layout on Mane, created when the phase that needs it begins. Data folders (`pamphlets/`, `notes/`, `extracted/`, `indexes/`, `logs/`) live under one data root outside the repository checkout and are excluded from assistant indexing (rule 16). `eval/`, `experiments/` and `docs/` live in the repository.

| Path | Contents | In git |
| --- | --- | --- |
| `pamphlets/` | Original PDFs, unchanged | No |
| `notes/household-stock.md` | The stock note | No, if it is personal; the shape is specified in the corpus doc |
| `extracted/<document-id>/` | One text file per page, plus the document record | No |
| `indexes/chroma/` | The local vector index | No |
| `indexes/keyword/` | The SQLite file, once phase 7 needs it | No |
| `logs/questions/` | Retrieval results and answers | No |
| `eval/` | Your question list and judgements | Yes, as long as the files do not paste pamphlet prose or prices |
| `experiments/` | Notebooks and comparison notes | Yes, with the same limit |
| `docs/` | This plan | Yes |

The git boundary matches constitution rule 15. A later `.gitignore` should encode this table. It is part of the first implementation phase, not part of this documentation change.

## What the vector store holds

For each chunk:

- `chunk_id`, formed as `<document-id>-p<page>`
- the page text
- `document_id`, `source_type` (`pamphlet` or `stock_note`), `store`, `title`
- `valid_from`, `valid_to` (a date or `unknown`)
- `page_number`
- `source_path`
- `extraction_method` (`text_layer`, `ocr`, or `empty`)
- `embedding_model`
- the vector itself, in the dimension that model produces

The stock note uses `page_number` 1 and `store` `household`.

Chroma runs as a library inside the Python process and writes the `indexes/chroma/` folder. It is not started as a network server.

## What is deliberately absent

- a structured offers table of product, price, and unit
- hybrid ranking, rerankers, and query rewriting
- multi-chunk pages, overlapping windows, and parent-child chunks
- an agent that decides which tool to call
- a user interface beyond the one page in `rag/serve.py`
- any call to a host other than local Ollama

Each of the retrieval absences has a door in phase 7. The door opens with a journal entry that names the failed questions. The offers table and the agent do not have a door in this plan.

## How a wrong answer is classified

| What you see | Class | Where to work |
| --- | --- | --- |
| The original page has the fact, the extracted file does not | Extraction | Phase 1 rules, OCR, or reading order |
| The extracted file has the fact, the retrieved set does not | Retrieval | k, the embedding model, metadata filter, or, later, keyword search |
| The retrieved set has the fact, the answer omits it or invents something else | Generation | Prompt rules, context length, or the chat model |
| The fact is on neither the PDF nor the stock note | Gap | The honest answer is that the collection does not show it |
| Two pamphlets disagree and the answer hides one of them | Generation | The “report both” rule |

Repair the earliest broken class. A generation change cannot fix an empty OCR page.

## Local operation

Ollama is bound to localhost and the Tailscale address of that server. Any cloud, turbo, or remote-model feature the installed version offers is switched off, and the exact switch is written in the journal during phase 0. Model pulls and package installs are the planned connected activity. After that, a question from the MacBook crosses only your tailnet, to Mane.

The check is observational: the process is not reachable from the public internet, and a normal question does not call a cloud model. The checklist is in phase 0 of the roadmap. The machine split is in [STRATEGY.md](STRATEGY.md).
