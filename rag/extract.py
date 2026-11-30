#!/usr/bin/env python3
"""Pipeline step 1. Provisional rule until the journal freezes one: no letter means OCR."""

import argparse
import json
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import pymupdf

OCR_DPI = 300  # not in the plan; tesseract's usual working resolution


def useful(text):
    return any(ch.isalpha() for ch in text)


def ocr(page):
    if not shutil.which("tesseract"):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        img = Path(tmp) / "page.png"
        page.get_pixmap(dpi=OCR_DPI).save(img)
        run = subprocess.run(["tesseract", str(img), "stdout", "-l", "deu"], capture_output=True)
    if run.returncode:
        print(run.stderr.decode()[:400])
        return ""
    return run.stdout.decode()


def extract(pdf, out, doc):
    src = pymupdf.open(pdf)
    pages, tesseract_missing = [], False
    for i, page in enumerate(src, start=1):
        text, method = page.get_text(), "text_layer"
        if not useful(text):
            got = ocr(page)
            if got is None:
                tesseract_missing = True
                text, method = "", "empty"
            elif useful(got):
                text, method = got, "ocr"
            else:
                text, method = "", "empty"
        (out / f"p{i}.txt").write_text(text)
        rec = {
            "document_id": doc["document_id"],
            "page_number": i,
            "char_count": len(text),
            "extraction_method": method,
            "source_path": str(pdf),
        }
        if method == "ocr":
            rec["ocr_languages"] = "deu"
        pages.append(rec)
        print(f"p{i} {method} {len(text)}")
    src.close()
    if tesseract_missing:
        print("tesseract is not installed; weak pages stay empty")
    (out / "pages.json").write_text(json.dumps(pages, indent=2) + "\n")
    (out / "document.json").write_text(json.dumps(doc, indent=2) + "\n")
    print(f"{len(pages)} pages. status stays needs_review until you compare them with the PDF")


def main():
    p = argparse.ArgumentParser(description="Extract one pamphlet PDF (docs/PIPELINE.md step 1)")
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--pdf", type=Path, required=True)
    p.add_argument("--document-id", required=True)
    p.add_argument("--store", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--valid-from", default="unknown")
    p.add_argument("--valid-to", default="unknown")
    a = p.parse_args()
    root = a.data_root.expanduser().resolve()
    pamphlets = root / "pamphlets"
    pamphlets.mkdir(parents=True, exist_ok=True)
    dest = pamphlets / f"{a.document_id}.pdf"
    if a.pdf.resolve() != dest:
        shutil.copy2(a.pdf, dest)
    out = root / "extracted" / a.document_id
    out.mkdir(parents=True, exist_ok=True)
    extract(dest, out, {
        "document_id": a.document_id,
        "source_type": "pamphlet",
        "store": a.store.lower(),
        "title": a.title,
        "valid_from": a.valid_from,
        "valid_to": a.valid_to,
        "language": "de",
        "source_path": str(dest),
        "added_on": date.today().isoformat(),
        "status": "needs_review",
    })


if __name__ == "__main__":
    main()
