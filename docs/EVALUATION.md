# Evaluation

Status: planned  
Date: 30 November 2026

Evaluation is how you decide whether the system is useful, and how you keep retrieval failures distinct from answer failures. You are the judge. A number is a summary of your marks, not a replacement for them.

Use this document in phase 4 in a small way (10 questions, retrieval only) and in full from phase 8.

## Two judgements

Every question gets two marks, made in this order.

1. **Retrieval.** Did the saved hits contain the page or pages that hold the fact? This mark ignores how nice the prose answer was.
2. **Answer.** Given those hits, did the answer stay inside them, cite them, and refuse when they were insufficient?

A fluent answer with the wrong pages retrieved is a retrieval failure. A correct page with an invented price is a generation failure. An empty extracted file is an extraction failure and is marked before either of those.

## What you write down before you run the question

Write the question and the expected evidence first. Looking at the hits first and then deciding what you “expected” inflates the score.

| Field | What to record |
| --- | --- |
| id | `q01` upwards |
| question | The words you will actually ask |
| category | One of the categories below |
| expected | The fact, the comparison, or “the collection does not show this” |
| supporting documents | Document ids, or “none” |
| supporting pages | Page numbers you confirmed in the PDF, or “none” |
| needs multiple sources | yes or no |
| honest response is a refusal | yes or no |

Keep pamphlet sentences and exact prices out of git if the sheet would otherwise become a copy of the flyer. A local private sheet may hold the prices. A committed sheet should refer to document ids and page numbers, and describe the expected fact in general terms (“the milk price on the cited Lidl page”, “refusal”).

## Categories

Use these once you have enough documents for them. With one pamphlet, use the first, the fourth, and the fifth, plus OCR-targeted questions if you have OCR pages. Add the cross-document categories when the second pamphlet is indexed.

| Category | What it teaches | First target count |
| --- | --- | --- |
| Direct fact | One product, price, or date on a page | 5 |
| Cross-document comparison | The same kind of item in two shops or two weeks | 3, after a second PDF |
| Disagreement | Two sources that do not say the same thing; the answer should show both | 2, after a second PDF |
| Stock plus pamphlet | The household note and an offer page | 3, in phase 6 and again in phase 8 |
| Unanswerable | A shop, product, or week that is not in the collection; the answer should refuse | 3 |
| Page-specific or OCR | A fact you know sits on a difficult page | 2 |

A full sheet of about 40 questions, in the proportions from the original programme, is the later form of this table after the collection is larger. It is not the bar for phase 5.

Suggested later proportions, when you want them: 10 direct, 10 cross-document, 5 disagreements, 5 synthesis, 5 unanswerable, 5 source-specific.

## Marks

### Retrieval, for a k you record on the sheet

For each question, from the saved hits only:

- relevant hit or not, for each of the k pages
- whether any relevant page appeared
- the rank of the first relevant page, or “absent”

From those marks you can compute, by hand if you want the vocabulary:

- **Precision at k.** Of the k pages returned, the fraction that were relevant. High precision means little noise.
- **Recall at k.** Of the pages you listed as supporting, the fraction that appeared in the k. High recall means you did not miss the evidence. With one supporting page, recall is 1 or 0.
- **Mean reciprocal rank.** Average, over questions, of 1 divided by the rank of the first relevant page. First place gives 1, second gives 1/2, third gives 1/3. An absent page contributes 0.

Relevant means you would be willing to cite that page for the expected fact. A page that shares a vague topic and does not contain the fact is not relevant.

Do the arithmetic only after the marks exist. The counts of hits and misses matter more than a single average.

### Answer

For each generated answer:

| Mark | Question you answer |
| --- | --- |
| Faithful | Is every offer claim present in the retrieved text? |
| Relevant | Does the answer address the question you asked? |
| Citations correct | Does each citation point at a hit that contains the claim? |
| Unsupported claims | List any price, date, product, or comparison you cannot find in the hits |
| Refusal correct | If the evidence is missing, did the answer say so? If the evidence is present, did it avoid a false refusal? |

A baseline answer with no retrieved pages is marked only to show what the chat model does alone. It is not a competing configuration of the system.

## What to expect

Semantic search is weak on numbers. Questions about exact prices, units (per kilo against per pack), and comparisons between shops will miss more often than questions about products. A recommendation from your stock is the hardest case. Record these misses. They are the useful result, not a sign that the plan failed.

## How to fill a row

1. Confirm the supporting page in the PDF viewer, or confirm that no page supports the question.
2. Confirm the fact is or is not in `extracted/`.
3. Run retrieval. Mark the hits. Stop here during phase 4.
4. From phase 5 on, generate from those hits and mark the answer.
5. If anything failed, assign one class: extraction, retrieval, generation, or true gap.
6. Write one sentence on the earliest broken stage.

Change nothing in the pipeline until the current sheet is filled. Then change one thing, under the roadmap, and copy the affected questions to new run records. Keep the old marks.

## Worked shapes

These are shapes, not results. They show how a mark should read.

**Direct fact, retrieval success, generation failure.** The milk page is hit 1 and the extracted text shows a price. The answer cites that page and states a different price. Class: generation. Repair: the prompt’s “copy prices” rule, then re-run this question. Do not re-embed the corpus.

**Direct fact, extraction failure.** The PDF shows a price inside a picture. The page file is empty or the digits are wrong. Retrieval could not have saved it. Class: extraction. Repair: OCR for that page, then re-embed that document, then re-run.

**Unanswerable, correct.** The question asks about a shop you have not ingested. Hits are unrelated. The answer says the collection does not show it. Retrieval can be marked irrelevant and the refusal still correct. Class: none.

**Stock question, incomplete retrieval.** The answer discusses offers and never mentions your note. The hits do not include `household-stock-p1`. Class: retrieval, even if every price in the answer is real. The answer was not yet about your kitchen.

**Disagreement, generation failure.** Lidl page 4 and Edeka page 2 are both hits and state different prices. The answer reports one price and a single shop. Class: generation. The comparison should have cited both.

## What not to use as proof

- the model’s confident tone
- a high similarity score with no look at the page
- an automated framework score, if you later run one, when it disagrees with the page in front of you
- a test on a question you wrote after seeing the hits

## Where the sheets live

Working copies with your real questions live in `eval/` locally. Commit a blank template only, or a sheet that contains questions and document ids without copied pamphlet text. The blank columns are:

`id, category, question, expected_kind, supporting_documents, supporting_pages, multi_source, should_refuse, retrieval_hit_rank, answer_faithful, answer_relevant, citations_ok, failure_class, note`
