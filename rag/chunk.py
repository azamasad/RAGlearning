#!/usr/bin/env python3
"""Pipeline step 2. One chunk per page. The stock note is one chunk."""

import argparse
import json
import re
from datetime import date
from pathlib import Path


def chunk_document(root, document_id):
    folder = Path(root) / "extracted" / document_id
    doc = json.loads((folder / "document.json").read_text())
    pages = json.loads((folder / "pages.json").read_text())
    chunks = []
    for page in pages:
        text = (folder / f"p{page['page_number']}.txt").read_text()
        item = {
            "chunk_id": f"{document_id}-p{page['page_number']}",
            "document_id": document_id,
            "page_number": page["page_number"],
            "text": text,
            "char_count": len(text),
            "extraction_method": page["extraction_method"],
            "source_path": page["source_path"],
            "source_type": doc["source_type"],
            "store": doc["store"],
            "title": doc["title"],
            "valid_from": doc["valid_from"],
            "valid_to": doc["valid_to"],
        }
        if page.get("ocr_languages"):
            item["ocr_languages"] = page["ocr_languages"]
        chunks.append(item)
    (folder / "chunks.json").write_text(json.dumps(chunks, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(chunks)} chunks in {folder / 'chunks.json'}")
    return chunks


def chunk_stock(root):
    root = Path(root)
    note = root / "notes" / "household-stock.md"
    if not note.is_file():
        raise SystemExit(f"stock note not found: {note}")
    text = note.read_text()
    found = re.search(r"Updated:\s*(\d{4}-\d{2}-\d{2})", text)
    folder = root / "extracted" / "household-stock"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "p1.txt").write_text(text)
    (folder / "document.json").write_text(json.dumps({
        "document_id": "household-stock",
        "source_type": "stock_note",
        "store": "household",
        "title": "Household stock",
        "valid_from": found.group(1) if found else "unknown",
        "valid_to": "unknown",
        "language": "de",
        "source_path": str(note.resolve()),
        "added_on": date.today().isoformat(),
        "status": "needs_review",
    }, indent=2) + "\n")
    (folder / "pages.json").write_text(json.dumps([{
        "document_id": "household-stock",
        "page_number": 1,
        "char_count": len(text),
        "extraction_method": "text_layer",
        "source_path": str(note.resolve()),
    }], indent=2) + "\n")
    return chunk_document(root, "household-stock")


def main():
    p = argparse.ArgumentParser(description="Write chunk records (docs/PIPELINE.md step 2)")
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--document-id")
    p.add_argument("--stock", action="store_true")
    a = p.parse_args()
    if a.stock:
        chunk_stock(a.data_root)
    elif a.document_id:
        chunk_document(a.data_root, a.document_id)
    else:
        p.error("pass --document-id or --stock")


if __name__ == "__main__":
    main()
