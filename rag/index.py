#!/usr/bin/env python3
"""Pipeline step 3. Persistent Chroma on disk, in this process, not a server."""

import argparse
import json
from pathlib import Path

import chromadb

from rag.ollama import DEFAULT_HOST, embed as ollama_embed


def collection(root, model):
    client = chromadb.PersistentClient(path=str(Path(root) / "indexes" / "chroma"))
    name = "pages-" + "".join(ch if ch.isalnum() else "-" for ch in model)[:50]
    try:
        return client.get_collection(name, embedding_function=None)
    except Exception:
        return client.create_collection(
            name, metadata={"hnsw:space": "cosine"}, embedding_function=None
        )


def index_document(root, document_id, model, embed):
    folder = Path(root) / "extracted" / document_id
    chunks = json.loads((folder / "chunks.json").read_text())
    col = collection(root, model)
    col.delete(where={"document_id": document_id})
    if not chunks:
        print("0 vectors")
        return 0
    vectors = [embed(chunk["text"] or " ") for chunk in chunks]
    col.upsert(
        ids=[chunk["chunk_id"] for chunk in chunks],
        embeddings=vectors,
        documents=[chunk["text"] or " " for chunk in chunks],
        metadatas=[{
            "chunk_id": chunk["chunk_id"],
            "document_id": chunk["document_id"],
            "source_type": chunk["source_type"],
            "store": chunk["store"],
            "title": chunk["title"],
            "valid_from": str(chunk["valid_from"]),
            "valid_to": str(chunk["valid_to"]),
            "page_number": int(chunk["page_number"]),
            "source_path": chunk["source_path"],
            "extraction_method": chunk["extraction_method"],
            "embedding_model": model,
        } for chunk in chunks],
    )
    print(f"model {model} dimension {len(vectors[0])} vectors {len(vectors)}")
    return len(vectors[0])


def main():
    p = argparse.ArgumentParser(description="Embed chunks into local Chroma (docs/PIPELINE.md step 3)")
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--document-id", required=True)
    p.add_argument("--embedding-model", required=True)
    p.add_argument("--ollama-host", default=DEFAULT_HOST)
    a = p.parse_args()
    index_document(
        a.data_root, a.document_id, a.embedding_model,
        lambda text: ollama_embed(a.ollama_host, a.embedding_model, text),
    )


if __name__ == "__main__":
    main()
