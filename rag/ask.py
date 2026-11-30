#!/usr/bin/env python3
"""Pipeline steps 4 and 5. Retrieval is saved before an answer is trusted."""

import argparse
import json
from datetime import datetime
from pathlib import Path

from rag.index import collection
from rag.ollama import DEFAULT_HOST, chat as ollama_chat, count_tokens as ollama_count, embed as ollama_embed

# Prompt budget. Pingpong sets the context window on Mane to 8192 tokens (D17).
CONTEXT = 8192
RULES = (
    "Use only the retrieved pages and the retrieved stock note. "
    "Every factual claim about an offer carries the document id and the page number. "
    "Copy prices, dates, quantities, and product names from the pages. "
    "If two pages disagree, report both claims and cite both. Do not pick a winner and do not average a price. "
    "If the pages do not contain the fact, say that the collection does not show it. "
    "The stock note describes the household. A pamphlet describes the shop for the dates on that document. "
    "If the validity dates are unknown, say they are unknown. "
    "Answer in the language of the question. Keep product names as printed when a translation would make them ambiguous."
)


def prompt_parts(question, hits):
    pages = "\n\n".join(
        f"[{hit['document_id']} page {hit['page_number']}]\n{hit['text']}" for hit in hits
    )
    return RULES, f"Question: {question}\n\nPages:\n{pages}"


def prompt_text(question, hits):
    system, user = prompt_parts(question, hits)
    return system + "\n" + user


def fit(question, hits, limit, count):
    kept = list(hits)
    dropped = []
    while kept and count(prompt_text(question, kept)) > limit:
        dropped.append(kept.pop()["chunk_id"])
    return kept, dropped


def retrieve(root, question, k, model, embed):
    col = collection(root, model)
    count = col.count()
    if count == 0:
        raise SystemExit("the index is empty")
    found = col.query(
        query_embeddings=[embed(question)],
        n_results=min(k, count),
        include=["documents", "metadatas", "distances"],
    )
    hits = []
    for cid, meta, text, dist in zip(
        found["ids"][0], found["metadatas"][0], found["documents"][0], found["distances"][0]
    ):
        hits.append({
            "chunk_id": cid,
            "document_id": meta["document_id"],
            "store": meta["store"],
            "page_number": meta["page_number"],
            "score": dist,
            "text": "" if text == " " else text,
        })
    return hits


def _seen(root, question):
    folder = Path(root) / "logs" / "questions"
    if not folder.exists():
        return False
    for path in folder.glob("*.json"):
        saved = json.loads(path.read_text())
        if saved.get("question") == question and saved.get("baseline_without_context"):
            return True
    return False


def ask(root, question, k, model, embed, chat=None, count=None, chat_model=None):
    hits = retrieve(root, question, k, model, embed)
    for hit in hits:
        line = next((ln for ln in hit["text"].splitlines() if ln.strip()), "")
        print(f"{hit['chunk_id']} {hit['store']} page {hit['page_number']} distance {hit['score']:.4f} {line[:120]}")
    kept, dropped = (hits, []) if chat is None else fit(question, hits, CONTEXT, count)
    baseline = None
    answer = ""
    if chat is not None:
        if not _seen(root, question):
            baseline = chat(None, question)
        system, user = prompt_parts(question, kept)
        answer = chat(system, user)
        print(answer)
    record = {
        "asked_at": datetime.now().isoformat(timespec="seconds"),
        "question": question,
        "embedding_model": model,
        "k": k,
        "hits": [{key: hit[key] for key in ("chunk_id", "score", "store", "page_number", "document_id")} for hit in hits],
        "dropped_for_context": dropped,
        "generation": "skipped" if chat is None else chat_model,
        "answer": answer,
        "citations": [{"document_id": hit["document_id"], "page_number": hit["page_number"]} for hit in kept],
    }
    if baseline is not None:
        record["baseline_without_context"] = baseline
    folder = Path(root) / "logs" / "questions"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (datetime.now().strftime("%Y%m%dT%H%M%S%f") + ".json")
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    print(path)
    return record


def main():
    p = argparse.ArgumentParser(description="Retrieve, then optionally answer (docs/PIPELINE.md steps 4 and 5)")
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--question", required=True)
    p.add_argument("--k", type=int, required=True)
    p.add_argument("--embedding-model", required=True)
    p.add_argument("--generate", action="store_true")
    p.add_argument("--chat-model", default="llama3.1:8b")
    p.add_argument("--ollama-host", default=DEFAULT_HOST)
    p.add_argument("--chat-host", default=None)
    a = p.parse_args()
    if a.k < 1:
        p.error("--k must be at least 1")
    embed = lambda text: ollama_embed(a.ollama_host, a.embedding_model, text)
    chat = None
    count = None
    if a.generate:
        host = a.chat_host or a.ollama_host
        chat = lambda system, user: ollama_chat(host, a.chat_model, user, system)
        count = lambda text: ollama_count(host, a.chat_model, text)
    ask(a.data_root, a.question, a.k, a.embedding_model, embed, chat, count, a.chat_model)


if __name__ == "__main__":
    main()
