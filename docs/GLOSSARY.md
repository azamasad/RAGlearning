# Glossary

The words used in the other documents, in the sense this project means them. Each entry says what the word means for a supermarket pamphlet. Look a word up when a phase uses it. The journal is where you restate it in your own voice.

## Answer

The chat model’s reply after retrieval. In this project an answer is either grounded in retrieved pages or it is a baseline produced with no pages. Only the grounded one is allowed to talk about your pamphlets.

## Baseline

The reply Ollama gives to the same question when no pamphlet pages are put in the prompt. It shows what the model will invent from general training. Phase 0 saves the first baseline. Phase 5 saves one beside a grounded answer.

## Chunk

The piece of text that is embedded and retrieved as one unit. Until a recorded failure says otherwise, a chunk is one PDF page. The stock note is one chunk. A chunk has an id, such as `lidl-2026-w48-p3`.

## Citation

The document id and page number attached to a claim. A citation is correct when that page’s saved text contains the claim. A citation to the wrong page, or to a page that was not retrieved, does not count.

## Context window

The amount of text the chat model can consider at once. It must hold the instructions, your question, and the retrieved pages. If the pages do not fit, the lowest-ranked pages are dropped and their ids are written on the run record. They are not dropped quietly.

## Cosine similarity

A score of how close two embeddings point. In this project it orders pages relative to a question. A higher score means “nearer in the embedding space of this model”. It does not mean the page is factually correct, and it is not a percentage of truth.

## Dense retrieval

Search by embeddings: the question and the pages are vectors, and the nearest vectors win. This is the only search from phase 3 until a keyword index is justified.

## Embedding

The list of numbers an embedding model produces for a text. Similar offers should land nearer each other than unrelated pages. The list’s length is the dimension, and it is fixed for a given model. Changing the model changes the geometry, so the index is rebuilt.

## Embedding model

The Ollama model that only produces embeddings. It is not the model that writes the answer. Its name and dimension are recorded in the journal at phase 3. It has to handle German.

## Extraction

Reading text out of a PDF page. A text layer is extracted with PyMuPDF. A picture of text is extracted with local OCR. The saved file, not the PDF, is what search will see later.

## Extraction method

The label on a page record: `text_layer`, `ocr`, or `empty`. It tells you how much to trust a later citation and which tool to rerun when the text is wrong.

## Faithfulness

The answer says only what the retrieved pages say. A true fact that was on a page you did not retrieve is still an unfaithful answer if the model used it, because the answer was not grounded in the hits. A missing fact that the model leaves missing is faithful.

## FTS5

The full-text search extension in SQLite. It finds chunks by the words in them. This project uses it, if at all, after semantic search misses a product name, a brand, or a price that is present in the extracted text.

## Generation

The step that writes the answer from the retrieved chunks. It is layer 7. It is judged only after retrieval is judged.

## Hallucination

A claim, delivered as if it were known, that the sources given to the model do not support. A baseline that invents this week’s milk price is a hallucination. A grounded answer that “corrects” a price is one too.

## Hybrid retrieval

A list built from both dense search and keyword search. The first version in this project, when phase 7 opens it, is deliberately simple and written down before it is trusted.

## Keyword search

Search for the words you typed, rather than for neighbouring meanings. “0,99” and a brand name are keyword problems more often than they are meaning problems.

## k / top-k

The number of chunks retrieval keeps. It is chosen in phase 4 and recorded. Raising k can raise recall and add noise. It is changed as its own experiment.

## LLM

A large language model. Here, the local chat model served by Ollama. It predicts a continuation of the prompt. It does not look up your files unless the pipeline puts those files in the prompt.

## Localhost

This computer, reached as a local address, not as a public service. Ollama is bound here. Chroma is not given a network address at all.

## Manifest

The document record plus the chunk records for one file. It is the table of contents of what was indexed.

## Metadata

The fields stored beside the text: shop, dates, page, path, extraction method, source type. Metadata does not make a page match. It lets you filter or explain a match once two pamphlets exist.

## MRR

Mean reciprocal rank. For each question, take 1 divided by the position of the first relevant page, then average across questions. It rewards systems that put a good page near the top. An absent good page scores 0 for that question.

## OCR

Optical character recognition. A local program reads letters out of a picture. It is the fallback for pamphlet pages whose text layer is missing or unusable. It makes mistakes, especially on digits, which is why those pages are marked `ocr`.

## Page

One page of the PDF, numbered as the viewer numbers it, starting at 1. The unit of citation in this project.

## Precision at k

Of the k retrieved pages, the share that are actually relevant. If k is 5 and 1 page contains the fact, precision at 5 is 1/5.

## Prompt

The full text sent to the chat model: the generation rules, the question, and the retrieved page texts. If it is not in the prompt, the model did not “use the corpus” for that turn.

## RAG

Retrieval-augmented generation. The system first retrieves passages from your own files, then asks a model to answer from those passages. Without the retrieval step, the model only has its training and the question.

## Recall at k

Of the pages you marked as supporting a question, the share that appeared in the k hits. If there is one supporting page and it was retrieved, recall is 1, even when the other hits are noise.

## Relevance

For retrieval: the page contains the evidence you would cite. For an answer: the reply addresses the question you asked. A faithful answer can still be irrelevant if it talks about the wrong product.

## Reranker

A second model that reorders an already retrieved list. It is on the later menu. It is not part of the first index.

## Retrieval

The step that returns chunks for a question and saves them. Layer 6. In the early phases it stops there, with no answer attached.

## Run record

The saved file for one attempt: question, hits, scores, and, later, the answer. If it was not saved, it does not count toward an exit test.

## Semantic similarity

Closeness of meaning as the embedding model represents it. Two pages can be semantically close and still state different prices. Two pages can state the same price and sit further apart if the wording differs. The neighbourhood is a property of the model, which is why you inspect it in phase 3.

## Source type

`pamphlet` or `stock_note`. It keeps shop evidence and household evidence from being the same kind of fact.

## Stock note

The Markdown file you maintain about what you have and what you are running low on. It is a document in the index. It is not an extract of the pamphlet.

## Text layer

Text stored in the PDF by whatever produced it, as opposed to pixels in a picture. PyMuPDF reads the text layer. If the layer is empty, the page is a picture as far as search is concerned, until OCR runs.

## Token

A piece of text the model consumes, often a word or a fragment of a word. German compounds and prices can split in ways you would not split them by hand. The context window is measured in tokens, which is why a “short” page can still be large.

## Usefulness rule

The written test, chosen after you see the first pamphlet, for whether a text layer is good enough to keep. Pages that fail it go to OCR. The rule is frozen until a page breaks it and you record the change.

## Vector

Another word for the embedding: an ordered list of numbers.

## Vector database

The store that keeps vectors and can return the nearest ones. Here that store is a local Chroma collection on disk, opened inside the Python process.

## Validity

The date range printed for a pamphlet. Stored as `valid_from` and `valid_to`, or `unknown`. An offer outside those dates is evidence about that week, not about today, once the dates are known.
