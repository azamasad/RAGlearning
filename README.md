# RAGlearning

A local, private knowledge assistant over supermarket pamphlets (Lidl, Edeka, and later other shops), built in small steps so that every part of retrieval-augmented generation can be explained afterwards.

The north star is in `docs/`. Commands, from the repo root, with the data folder outside the repo:

```bash
python3 -m rag.extract --data-root ~/rag-data --pdf FILE --document-id ID --store lidl --title TITLE
python3 -m rag.chunk --data-root ~/rag-data --document-id ID
python3 -m rag.index --data-root ~/rag-data --document-id ID --embedding-model MODEL
python3 -m rag.ask --data-root ~/rag-data --question "..." --k K --embedding-model MODEL
python3 -m rag.ask --data-root ~/rag-data --question "..." --k K --embedding-model MODEL --generate
python3 -m rag.chunk --data-root ~/rag-data --stock
python3 -m rag.serve --data-root ~/rag-data --embedding-model MODEL
```

`--generate` is the answer step. Without it, retrieval is saved and no answer is written. The embedding model name is yours to choose and record. Keyword search is not built.

## What this is

You use a MacBook. Mane and Firmino are the servers. The one-page split is [docs/STRATEGY.md](docs/STRATEGY.md).

You drop a pamphlet PDF onto Mane. The pipeline extracts the text of each page, including local OCR when a page is only a picture, stores one searchable chunk per page, and answers questions from those pages. Answers name the file and the page. A short household stock note can sit beside the pamphlets so a question can consider what you already have.

Models run through Ollama on your own machines, reached over Tailscale. There are no API keys and no cloud model calls.

## Reading order

Read these in order once. After that, keep the roadmap and the journal beside the work.

| Order | Document | What it decides |
| --- | --- | --- |
| 0 | [docs/STRATEGY.md](docs/STRATEGY.md) | Which machine does which step |
| 1 | [docs/CONSTITUTION.md](docs/CONSTITUTION.md) | The rules that later work is not allowed to break |
| 2 | [docs/DECISIONS.md](docs/DECISIONS.md) | What we already chose, and why |
| 3 | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | How a PDF becomes a cited answer |
| 4 | [docs/CORPUS.md](docs/CORPUS.md) | Which files belong in the collection, and how they are named |
| 5 | [docs/PIPELINE.md](docs/PIPELINE.md) | The steps, the records they produce, and the checks at each step |
| 6 | [docs/ROADMAP.md](docs/ROADMAP.md) | The build order and the exit test for each phase |
| 7 | [docs/EVALUATION.md](docs/EVALUATION.md) | How to judge retrieval and answers separately |
| 8 | [docs/GLOSSARY.md](docs/GLOSSARY.md) | The words you should be able to say in your own voice |
| 9 | [docs/JOURNAL.md](docs/JOURNAL.md) | Blank pages to fill while building, so the explanation survives |

## How to use the plan

Stay on the current roadmap phase until its exit test is true. A running script is not the exit test. The exit test is that you can point at the saved files and explain what they mean.

When an answer is wrong, follow the check in the constitution: original page, extracted text, retrieved pages, then the wording of the answer. Change one thing, record it in the journal, and look again.

The glossary is a reference, not a course. Look up a word when it appears in the phase you are building.
