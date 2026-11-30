import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rag.extract import extract  # noqa: E402


def pdf_of(path, pages):
    doc = pymupdf.open()
    for kind, value in pages:
        page = doc.new_page()
        if kind == "text":
            page.insert_text((72, 72), value)
        elif kind == "image":
            src = pymupdf.open()
            drawn = src.new_page(width=500, height=80)
            drawn.insert_text((10, 50), value)
            png = path.with_suffix(".png")
            drawn.get_pixmap(dpi=150).save(png)
            src.close()
            page.insert_image(pymupdf.Rect(72, 72, 472, 152), filename=str(png))
    doc.save(path)
    doc.close()


def run(root, pdf, document_id="lidl-2026-w48", store="Lidl", **extra):
    cmd = [
        sys.executable, str(ROOT / "rag" / "extract.py"),
        "--data-root", str(root), "--pdf", str(pdf),
        "--document-id", document_id, "--store", store, "--title", "Lidl weekly pamphlet",
    ]
    for key, value in extra.items():
        cmd += ["--" + key.replace("_", "-"), value]
    return subprocess.run(cmd, capture_output=True, text=True)


class ExtractTests(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = tmp / "in.pdf"
            pdf_of(src, [
                ("text", "Straße Milch"),
                ("text", "0,99"),
                ("image", "Butter"),
                ("blank", ""),
            ])
            before = hashlib.sha256(src.read_bytes()).hexdigest()
            result = run(tmp / "data", src, valid_from="2026-11-24", valid_to="2026-11-29")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(), before)

            out = tmp / "data" / "extracted" / "lidl-2026-w48"
            pages = json.loads((out / "pages.json").read_text())
            doc = json.loads((out / "document.json").read_text())
            self.assertEqual(len(pages), 4)
            self.assertEqual(pages[0]["extraction_method"], "text_layer")
            self.assertIn("Straße", (out / "p1.txt").read_text())
            self.assertEqual(pages[1]["extraction_method"], "text_layer")
            self.assertIn("0,99", (out / "p2.txt").read_text())
            self.assertEqual(pages[2]["extraction_method"], "ocr")
            self.assertIn("Butter", (out / "p3.txt").read_text())
            self.assertEqual(pages[2]["ocr_languages"], "deu")
            self.assertEqual(pages[3]["extraction_method"], "empty")
            self.assertEqual((out / "p4.txt").read_text(), "")
            self.assertNotIn("ocr_languages", pages[3])
            for page in pages:
                self.assertEqual(page["char_count"], len((out / f"p{page['page_number']}.txt").read_text()))
            self.assertEqual(doc["store"], "lidl")
            self.assertEqual(doc["status"], "needs_review")
            self.assertEqual(doc["valid_from"], "2026-11-24")
            self.assertTrue((tmp / "data" / "pamphlets" / "lidl-2026-w48.pdf").is_file())

    def test_rerun_drops_stale_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            first, second = tmp / "two.pdf", tmp / "one.pdf"
            pdf_of(first, [("text", "Seite eins"), ("text", "Seite zwei")])
            pdf_of(second, [("text", "Nur eins")])
            data = tmp / "data"
            self.assertEqual(run(data, first).returncode, 0)
            self.assertEqual(run(data, second).returncode, 0)
            out = data / "extracted" / "lidl-2026-w48"
            self.assertFalse((out / "p2.txt").exists())
            self.assertEqual(len(json.loads((out / "pages.json").read_text())), 1)

    def test_rejects_a_path_as_document_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = tmp / "in.pdf"
            pdf_of(src, [("text", "Milch")])
            result = run(tmp / "data", src, document_id="../outside")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((tmp / "outside.pdf").exists())

    def test_missing_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run(Path(tmp) / "data", Path(tmp) / "missing.pdf")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("pdf not found", result.stderr)

    def test_missing_tesseract_marks_the_page_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = tmp / "in.pdf"
            pdf_of(src, [("blank", "")])
            import rag.extract as mod
            saved = mod.shutil.which
            try:
                mod.shutil.which = lambda name: None
                out = tmp / "out"
                out.mkdir()
                extract(src, out, {"document_id": "x"})
            finally:
                mod.shutil.which = saved
            pages = json.loads((out / "pages.json").read_text())
            self.assertEqual(pages[0]["extraction_method"], "empty")


if __name__ == "__main__":
    unittest.main()
