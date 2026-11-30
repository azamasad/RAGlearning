import json
import sys
import tempfile
import threading
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rag.ask import ask, fit, prompt_text  # noqa: E402
from rag.chunk import chunk_document, chunk_stock  # noqa: E402
from rag.index import collection, index_document  # noqa: E402
from rag.serve import serve  # noqa: E402


def embed(text):
    words = set(text.lower().replace("ß", "ss").split())
    vocab = ["milch", "reis", "butter", "kaffee", "running"]
    return [float(any(word.startswith(token) for word in words)) for token in vocab]


def write_doc(root, document_id, pages, store="lidl"):
    folder = root / "extracted" / document_id
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "document.json").write_text(json.dumps({
        "document_id": document_id, "source_type": "pamphlet", "store": store,
        "title": "t", "valid_from": "unknown", "valid_to": "unknown",
    }))
    records = []
    for number, text in enumerate(pages, start=1):
        (folder / f"p{number}.txt").write_text(text)
        records.append({
            "document_id": document_id, "page_number": number, "char_count": len(text),
            "extraction_method": "text_layer", "source_path": str(folder / "x.pdf"),
        })
    (folder / "pages.json").write_text(json.dumps(records))
    return chunk_document(root, document_id)


class PipelineTests(unittest.TestCase):
    def test_chunk_matches_the_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            chunks = write_doc(Path(tmp), "lidl-2026-w48", ["Straße Milch 0,99"])
            self.assertEqual(chunks[0]["chunk_id"], "lidl-2026-w48-p1")
            self.assertEqual(chunks[0]["text"], "Straße Milch 0,99")
            self.assertEqual(len(chunks), 1)

    def test_retrieve_and_reindex(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(root, "lidl-2026-w48", ["Milch 0,99", "Reis"])
            index_document(root, "lidl-2026-w48", "fake", embed)
            record = ask(root, "Milch", 1, "fake", embed)
            self.assertEqual(record["generation"], "skipped")
            self.assertEqual(record["hits"][0]["chunk_id"], "lidl-2026-w48-p1")
            log = next((root / "logs" / "questions").glob("*.json"))
            self.assertNotIn("0,99", log.read_text())

            write_doc(root, "lidl-2026-w48", ["Reis"])
            index_document(root, "lidl-2026-w48", "fake", embed)
            self.assertEqual(collection(root, "fake").count(), 1)

    def test_prompt_drops_the_lowest_page(self):
        hits = [
            {"chunk_id": "a-p1", "document_id": "a", "page_number": 1, "text": "one"},
            {"chunk_id": "a-p2", "document_id": "a", "page_number": 2, "text": "two"},
        ]
        limit = len(prompt_text("price", hits[:1]))
        kept, dropped = fit("price", hits, limit, len)
        self.assertEqual([hit["chunk_id"] for hit in kept], ["a-p1"])
        self.assertEqual(dropped, ["a-p2"])
        self.assertIn("collection does not show it", prompt_text("price", hits))
        self.assertIn("Do not pick a winner", prompt_text("price", hits))

    def test_answer_saves_a_baseline_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_doc(root, "lidl-2026-w48", ["Milch 0,99"])
            index_document(root, "lidl-2026-w48", "fake", embed)

            def chat(system, user):
                return "no pages" if system is None else "Milch is on lidl-2026-w48 page 1"

            first = ask(root, "Milch", 1, "fake", embed, chat, len, "llama3.1:8b")
            second = ask(root, "Milch", 1, "fake", embed, chat, len, "llama3.1:8b")
            self.assertEqual(first["baseline_without_context"], "no pages")
            self.assertNotIn("baseline_without_context", second)
            self.assertEqual(first["citations"], [{"document_id": "lidl-2026-w48", "page_number": 1}])

    def test_stock_and_pamphlet_are_both_retrieved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "notes").mkdir()
            (root / "notes" / "household-stock.md").write_text(
                "# Household stock\n\nUpdated: 2026-11-30\n\n## Running low\n- Kaffee\n"
            )
            chunk_stock(root)
            write_doc(root, "lidl-2026-w48", ["Kaffee 4,99"])
            index_document(root, "household-stock", "fake", embed)
            index_document(root, "lidl-2026-w48", "fake", embed)
            record = ask(root, "Kaffee running low", 2, "fake", embed)
            self.assertEqual(
                {hit["chunk_id"] for hit in record["hits"]},
                {"household-stock-p1", "lidl-2026-w48-p1"},
            )
            stock = json.loads((root / "extracted" / "household-stock" / "document.json").read_text())
            self.assertEqual(stock["valid_from"], "2026-11-30")
            self.assertEqual(stock["store"], "household")

    def test_page_upload_and_question(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            httpd = serve(root, "fake", "127.0.0.1", 0, embed, lambda system, user: "cited", len, "llama3.1:8b")
            threading.Thread(target=httpd.serve_forever, daemon=True).start()
            port = httpd.server_address[1]
            pdf = pymupdf.open()
            page = pdf.new_page()
            page.insert_text((72, 72), "Milch 0,99")
            blob = pdf.tobytes()
            pdf.close()
            boundary = "----bound"
            body = (
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"document_id\"\r\n\r\nlidl-2026-w48\r\n"
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"store\"\r\n\r\nlidl\r\n"
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"title\"\r\n\r\nweekly\r\n"
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"pdf\"; filename=\"a.pdf\"\r\n"
                f"Content-Type: application/pdf\r\n\r\n"
            ).encode() + blob + f"\r\n--{boundary}--\r\n".encode()
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/upload", data=body,
                headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            )
            urllib.request.urlopen(req).read()
            for _ in range(50):
                status = urllib.request.urlopen(f"http://127.0.0.1:{port}/status/lidl-2026-w48").read().decode()
                if "done" in status:
                    break
            else:
                self.fail(status)
            ask_body = urllib.parse.urlencode({"question": "Milch", "k": "1"}).encode()
            page = urllib.request.urlopen(
                urllib.request.Request(f"http://127.0.0.1:{port}/ask", data=ask_body)
            ).read().decode()
            self.assertIn("lidl-2026-w48-p1", page)
            self.assertIn("cited", page)
            self.assertLess(page.index("Pages"), page.index("Answer"))
            self.assertIn("Milch", page)
            httpd.shutdown()
            httpd.server_close()

    def test_refuses_a_public_bind(self):
        with self.assertRaises(SystemExit):
            serve(Path("/tmp"), "fake", "0.0.0.0", 0, embed, None, None, "llama3.1:8b")


if __name__ == "__main__":
    unittest.main()
