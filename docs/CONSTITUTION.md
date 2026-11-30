# Constitution

Status: active  
Date: 30 November 2026

This constitution is the constraint set for the supermarket RAG project. If a later idea conflicts with it, the constitution wins until the decision log changes it on purpose.

The project exists so you can build a personal document assistant and, later, explain how it works without relying on memory of a chat. The pamphlets are the material. The understanding is the result.

## Purpose

Build a local system that:

- reads supermarket pamphlet PDFs that contain text, pictures, and mixed layouts
- answers questions from the extracted pages
- cites the file and the page
- says when the pages do not support an answer
- can take a household stock note into account when that note was actually retrieved
- stays on your own machines, reached from the MacBook over Tailscale

## Rules

1. **Local runtime.** Models run through Ollama on Mane and, later, on Firmino. The MacBook holds neither models nor the index. Embeddings, OCR, and Chroma stay on Mane. Ollama and the RAG service are reachable on localhost and over your Tailscale tailnet, and not on the public internet. Documents are never sent to an online converter, hosted notebook, or hosted database.
2. **No API keys.** The project does not call external LLM or embedding APIs, and it does not grow a configuration slot for one.
3. **Installation is the connected step.** Model weights, language packs, and Python packages may be downloaded once, on purpose, and recorded. After that, ingestion, search, and answering must be able to run with no internet access. Traffic between your own machines is allowed.
4. **The pamphlet is read by the pipeline.** Products and prices are not typed in by hand. The text that is searched is the text the extractor saved.
5. **Document identity is allowed.** You may record which shop a file belongs to, the validity dates printed on it, and the local path. That is the label on the folder, not a transcription of the offers.
6. **Every factual claim has a source, or an explicit gap.** A price, a date, a product, or a comparison is tied to a document id and a page. If the retrieved pages do not contain it, the answer says the collection does not show it.
7. **Judge retrieval before judging the answer.** Save the pages that were retrieved. Decide whether they were the right pages. Only then decide whether the answer stayed inside them.
8. **The three-step check.** When something is wrong, look in this order: the original PDF page, the extracted text of that page, the pages that retrieval returned. The answer text is the last place you look.
9. **One chunk is one page** until a written failure in the journal shows that a page is the wrong unit. The stock note is one chunk for as long as it fits on a page or two.
10. **Save the extracted text.** The PDF remains the original. Search and answering use the saved page text, so you can read exactly what the system was able to see.
11. **One change at a time.** A new model, a new chunk size, a new number of pages, or a new search method is a single experiment with a before and an after in the journal.
12. **You can explain every component that is switched on.** A library, model, or index earns its place when you can say what it receives, what it stores, and what a failure looks like. Frameworks that hide those steps wait until that explanation is easy without them.
13. **Human judgement is the score.** Your inspection of pages and answers is the measure of correctness. An automated score may be added later as a second opinion. It does not replace the inspection.
14. **One subject.** The collection is supermarket pamphlets plus the household stock note. Other topics wait until this collection has a complete, explained loop.
15. **Copyrighted sources stay out of git.** PDFs, extracted pamphlet text, and generated answers about those pamphlets remain local. The repository holds the plan, the code (when it exists), and notes that do not copy the pamphlets.
16. **Development tools do not read your data.** An AI coding assistant (Cursor on Mane or Firmino, or a cloud agent) may send what it reads to a cloud model. Pamphlet PDFs, extracted text, the stock note, and the question log live in a data folder outside the repository and are excluded from assistant indexing. When you want help with one page, paste a short excerpt on purpose. The system itself still never calls a cloud model.

## What “done” means for a phase

A phase is done when its exit test in the roadmap is true and you have written the matching journal page in your own words. Moving on because the programme listed a next week is a break of this rule.

## Outside this project

These are real techniques. They are not part of this system until the roadmap’s later menu is opened by a recorded failure, and several of them stay outside even then:

- autonomous or multi-agent systems
- fine-tuning and model training
- knowledge graphs and GraphRAG
- LangChain, LlamaIndex, and other orchestration frameworks, until the pipeline is explainable without them
- Kubernetes, distributed deployment, and production infrastructure
- cloud inference, cloud OCR, and cloud vector databases
- a hand-maintained price database
- live browsing of shop websites during answering
- automated scraping of shop websites
- automatic purchasing

## How to change a rule

Write a new entry in [DECISIONS.md](DECISIONS.md) that names the rule, the reason, and the date. Then update this file so the active rule and the log agree. A change that lives only in a chat does not count.
