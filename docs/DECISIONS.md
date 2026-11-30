# Decision log

Decisions made before any code, on 30 November 2026. Each one is the reason a later implementation choice should go a certain way. Revisit a decision only by adding a new entry. Do not silently overwrite the reason.

The constitution is the rulebook. This file is the history.

## D1 — The corpus is supermarket pamphlets

**Decision.** The first and only subject is local PDF pamphlets from shops, starting with Lidl and Edeka.  
**Because.** You will actually ask these questions, the PDFs contain text and images, and you do not want to type the offers in. That combination teaches extraction, retrieval, and grounded answers on material you can check by eye.  
**Revisit when.** The page loop in phases 1 to 5 works, and you deliberately want a second subject.

## D2 — Deals are not transcribed by hand

**Decision.** Products, prices, and units enter the system only through extraction or OCR of the PDF.  
**Because.** Hand-copied offers would skip the part of the pipeline you are trying to understand, and they would create a second source of truth that can drift from the page.  
**Revisit when.** A journal entry shows that a class of pages cannot be extracted or OCR’d well enough to retrieve. The remedy is a better extraction experiment, still automatic. A hand-built price table remains outside the project.

## D3 — Understanding is the deliverable

**Decision.** The work is organised so that after each phase you can explain what just happened. The journal is part of the system, not optional homework.  
**Because.** The aim is to be able to explain the pipeline later. A working demo that you cannot narrate has missed the point.  
**Revisit when.** You can give the explanation in [JOURNAL.md](JOURNAL.md) without reading it first.

## D4 — Local Ollama only, no API keys

**Decision.** Chat and embeddings both go through Ollama on localhost. No cloud model feature, no external API, no key in the environment.  
**Because.** The assistant is personal and the documents are private. “The library defaulted to local” is not good enough; the network behaviour has to be checked.  
**Revisit when.** Never for this project’s definition of success. A cloud experiment would be a different project.

## D5 — Plain Python before frameworks

**Decision.** The pipeline is written as ordinary Python you can read: extract, save, chunk, embed, store, search, prompt. LangChain and LlamaIndex are not dependencies at the start.  
**Because.** Those frameworks hide the steps you need to be able to point at. They can be explored later as a comparison, once you know what they are wrapping.  
**Revisit when.** Phase 9 is done and you want a side experiment that reimplements one step with a framework, recorded as a comparison.

## D6 — One page is one chunk

**Decision.** The first index embeds each pamphlet page as a single chunk. The stock note is a single chunk.  
**Because.** A flyer page is the unit you already use when you check a citation. Smaller chunks, overlaps, and parent-child schemes are answers to a failure you have not seen yet.  
**Revisit when.** The retrieval log shows the right product is on a retrieved page but is buried, or the right page never appears because the page mixes too many topics. That note opens phase 7.

## D7 — Text layer first, local OCR for weak pages

**Decision.** Every page is extracted with PyMuPDF. A page whose text layer is empty or unusable is sent through local OCR (Tesseract, via OCRmyPDF or an equivalent local tool) with the German language pack. The method is stored on the page record.  
**Because.** Many pamphlet pages are real text, and OCR is slower and noisier. Some prices exist only in pictures, and those pages are invisible to search until OCR runs.  
**Revisit when.** The first pamphlet has been compared page by page and the written rule for “unusable text layer” needs a new threshold.  
**Added 30 November 2026.** Tesseract is often poor on pamphlets (large price digits, stylised fonts, text over photos). When the page comparison shows that, run one experiment on the same pages: a local vision model through Ollama reads the page image instead. Compare the two by eye. Speed is not a concern here, but memory is (see D17). Verify that the chosen model reads German well before trusting it.

## D8 — Chroma now, keyword search after a miss

**Decision.** Vectors live in a local persistent Chroma database, in-process, as files on disk. SQLite FTS5 keyword search is planned and is built only after semantic search misses exact product names, brands, or prices.  
**Because.** You need to see what vector search does well and what it misses. Building hybrid search on day one hides that lesson and adds a ranking scheme you would have to invent without evidence.  
**Revisit when.** Phase 4’s question log shows repeated misses that a word search would have caught.

## D9 — Stock is a note, not an inventory app

**Decision.** What you already have is a Markdown note you edit yourself. It is ingested as its own document. Recommendations happen by retrieving that note together with pamphlet pages.  
**Because.** “Given my stock, what is worth buying?” is a RAG question. A stock-keeping application is a second product.  
**Revisit when.** You want quantities, barcodes, or purchase history. That would be a new decision, and it still would not mean hand-copying the pamphlet.

## D10 — German is a requirement

**Decision.** Pamphlets are German. OCR uses a German language pack. The embedding model and the chat model must handle German. Questions may be in German or English. Prices and product names are preserved as printed, including umlauts and ß.  
**Because.** An English-only embedding model will put the right page far away from a German question, and a chat model that “helpfully” translates prices will corrupt the answer.  
**Revisit when.** You add a pamphlet in another language. Add that language to OCR and record whether the same models still retrieve it.

## D11 — Metadata is stored from the first document

**Decision.** Shop, validity dates, path, page number, and extraction method are stored with every chunk from the beginning. Filtering on that metadata waits until a retrieved set mixes shops or weeks in a way that hurts an answer.  
**Because.** Adding metadata later means reprocessing. Using every filter before you have two pamphlets adds nothing to look at.  
**Revisit when.** Two or more pamphlets are in the index and a question about one shop regularly returns another shop’s pages.

## D12 — The interface waits

**Decision.** Phases 1 to 5 run from a notebook or a small Python command. After phase 5’s exit is true, a small web page served from Mane wraps the same functions: upload a PDF, see per-page extraction status, ask a question, see the retrieved pages above the answer. It is opened from the MacBook browser. Uploads return at once and the work runs on Mane. It binds to localhost and the private network only, with no login (amended 30 November 2026; it was phase 9).  
**Because.** A screen too early makes it easier to stop looking at the retrieved pages. After phase 5 you have already looked at them by hand, and the page makes uploading and asking practical from the MacBook.  
**Revisit when.** The page hides the retrieved pages or the extraction status, or you want to expose it beyond your private network.

## D13 — Start with one PDF

**Decision.** Phase 1 through phase 5 run on a single pamphlet. A second shop or a second week is added after one grounded question-and-citation loop works.  
**Because.** Two dozen documents would multiply extraction problems before you have learned what one page looks like in the index.  
**Revisit when.** The phase 5 exit test is true for that first file.

## D14 — Retrieval settings are frozen until recorded

**Decision.** The chat model name, the embedding model name, the vector dimension, the OCR usefulness rule, and the number of pages retrieved (k) are chosen during the phase that first needs them and written in the journal. They are not guessed in this plan.  
**Because.** Those numbers depend on your machine and on the first real PDF. Inventing them now would look like engineering and would be fiction.  
**Revisit when.** An experiment changes one of them. The journal keeps the old value and the new value.

## D15 — The eight-week programme is background

**Decision.** The November 2026 eight-week programme is the source of the architecture and the principles. [ROADMAP.md](ROADMAP.md) replaces it as the working plan for this corpus.  
**Because.** The weekly programme assumed a mixed reading collection and a long run-up before a useful loop. This project learns the same ideas by building the pamphlet loop.  
**Revisit when.** You want a second corpus. Reuse the same phases. Do not restart a parallel curriculum.

## D16 — MacBook is the client, Mane holds the index

**Decision.** The MacBook is only an access point, over the Tailscale tailnet you already run. Mane is the RAG server: files, extraction, embeddings, Chroma, retrieval, and the first answers (`llama3.1:8b`). Firmino is unused until a written switch sends the already-retrieved prompt to `qwen3:30b-a3b-instruct-2507-q4_K_M`. Firmino does not keep a second index. Pingpong is not modified. This amends the localhost-only wording in D4. The ban on cloud models and API keys stands.  
**Because.** Both machines are servers, and you work from the MacBook. Mane can keep a small embedding model beside an 8B. Firmino loads one model at a time, so it is a poor place to embed every question, and it is the right place for the German 30B answer once the 8B is visibly weak.  
**Revisit when.** You turn on the Firmino answer step, or you decide the 8B on Mane is enough and Firmino stays unused.

## D17 — Mane’s Ollama is shared with Pingpong

**Decision.** RAG uses the same Ollama on Mane that Pingpong uses. RAG changes no Ollama setting and no model Pingpong depends on. RAG answers use `llama3.1:8b`, which is already installed, plus one small embedding model. A vision model for OCR is a deliberate experiment run when Pingpong is idle. Pingpong’s global context length of 8192 tokens applies, so the real prompt size is measured in phase 5, and a prompt that would be cut is reduced and logged instead. RAG calls Ollama directly and does not pass through Pingpong’s queue, so questions are not asked while Pingpong is busy.  
**Because.** The two projects share one 16 GB machine and one GPU memory limit. Pingpong’s router limits itself to one request at a time and assumes it controls the queue.  
**Revisit when.** A measured collision, eviction, or truncation shows this is not enough, or Pingpong’s settings change.

## D18 — Development tools stay away from the data

**Decision.** Code is written in this repository and runs on Mane, and later Firmino, where Cursor can run and check it. Pamphlet PDFs, extracted text, the stock note, and the question log sit in a data folder outside the repository and outside assistant indexing. Excerpts are shared with an assistant only on purpose. Shop websites are not scraped automatically. A leaflet page saved by hand is an allowed second source type, used to compare extraction quality.  
**Because.** A cloud-backed coding assistant can send what it reads to a cloud model, which would break the privacy rule for the stock note and the logs. Scraping adds a second project, breaks when sites change, may breach site terms, and would remove the extraction problem you are trying to learn from.  
**Revisit when.** You decide the pamphlets themselves are public enough to share with the assistant. The stock note and the question log stay private either way.
