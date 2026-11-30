#!/usr/bin/env python3
"""Small page on Mane. Upload returns at once. Hits are shown above the answer."""

import argparse
import html
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from rag.ask import ask
from rag.chunk import chunk_document
from rag.extract import ingest
from rag.index import index_document
from rag.ollama import DEFAULT_HOST, chat as ollama_chat, count_tokens, embed as ollama_embed

CHAT_MODEL = "llama3.1:8b"
PAGE = """<!doctype html>
<meta charset="utf-8">
<title>Pamphlets</title>
<h1>Pamphlets</h1>
<form action="/upload" method="post" enctype="multipart/form-data">
<p>PDF <input type="file" name="pdf" required></p>
<p>Document id <input name="document_id" required placeholder="lidl-2026-w48"></p>
<p>Store <input name="store" required placeholder="lidl"></p>
<p>Title <input name="title" required></p>
<p>Valid from <input name="valid_from" placeholder="unknown"></p>
<p>Valid to <input name="valid_to" placeholder="unknown"></p>
<p><button>Upload</button></p>
</form>
<form action="/ask" method="post">
<p>Question <input name="question" required size="60"></p>
<p>k <input name="k" required></p>
<p><button>Ask</button></p>
</form>
"""


def _job(server, document_id, pdf, store, title, valid_from, valid_to):
    folder = Path(server.root) / "extracted" / document_id
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "job.txt").write_text("running\n")
    try:
        with server.lock:
            ingest(server.root, pdf, document_id, store, title, valid_from, valid_to)
            chunk_document(server.root, document_id)
            index_document(server.root, document_id, server.model, server.embed)
        (folder / "job.txt").write_text("done\n")
    except Exception as exc:
        (folder / "job.txt").write_text("error: " + str(exc) + "\n")


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, status=200):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self._send(PAGE)
            return
        if path.startswith("/status/"):
            document_id = unquote(path.split("/", 2)[2])
            if document_id != Path(document_id).name or document_id in {".", ".."}:
                self._send("not found", 404)
                return
            folder = Path(self.server.root) / "extracted" / document_id
            job = (folder / "job.txt").read_text() if (folder / "job.txt").exists() else "missing"
            pages = ""
            if (folder / "pages.json").exists():
                pages = "<pre>" + html.escape((folder / "pages.json").read_text()) + "</pre>"
            refresh = '<meta http-equiv="refresh" content="2">' if job.startswith("running") else ""
            self._send(f"<!doctype html>{refresh}<p>{html.escape(job)}</p>{pages}<p><a href='/'>Back</a></p>")
            return
        self._send("not found", 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        kind = self.headers.get("Content-Type", "")
        if urlparse(self.path).path == "/upload":
            fields, pdf = _multipart(kind, raw)
            document_id = fields.get("document_id", "")
            saved = Path(self.server.root) / "pamphlets"
            saved.mkdir(parents=True, exist_ok=True)
            target = saved / f"{document_id}.upload.pdf"
            target.write_bytes(pdf)
            threading.Thread(target=_job, args=(
                self.server, document_id, target, fields.get("store", ""), fields.get("title", ""),
                fields.get("valid_from") or "unknown", fields.get("valid_to") or "unknown",
            ), daemon=True).start()
            self._send(f"<!doctype html><meta http-equiv='refresh' content='0;url=/status/{html.escape(document_id)}'>")
            return
        fields = {key: values[0] for key, values in parse_qs(raw.decode()).items()}
        try:
            with self.server.lock:
                record = ask(
                    self.server.root, fields["question"], int(fields["k"]), self.server.model,
                    self.server.embed, self.server.chat, self.server.count, self.server.chat_model,
                )
        except SystemExit as exc:
            self._send("<p>" + html.escape(str(exc)) + "</p>", 400)
            return
        blocks = []
        for hit in record["hits"]:
            text_path = Path(self.server.root) / "extracted" / hit["document_id"] / f"p{hit['page_number']}.txt"
            preview = text_path.read_text()[:500] if text_path.is_file() else ""
            blocks.append(
                f"<h3>{html.escape(hit['chunk_id'])} distance {hit['score']:.4f}</h3><pre>{html.escape(preview)}</pre>"
            )
        self._send(
            "<!doctype html><h2>Pages</h2>" + "".join(blocks) + "<h2>Answer</h2><pre>"
            + html.escape(record["answer"]) + "</pre><p><a href='/'>Back</a></p>"
        )

    def log_message(self, fmt, *args):
        return


def _multipart(content_type, raw):
    import email
    from email.policy import default
    msg = email.message_from_bytes(
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode() + raw,
        policy=default,
    )
    fields, pdf = {}, b""
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        data = part.get_payload(decode=True) or b""
        if name == "pdf":
            pdf = data
        else:
            fields[name] = data.decode()
    return fields, pdf


def serve(root, model, host, port, embed, chat, count, chat_model):
    if host in {"0.0.0.0", "::", ""}:
        raise SystemExit("refuse a public bind; pass 127.0.0.1 or a Tailscale address")
    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.root = str(Path(root).expanduser().resolve())
    httpd.model = model
    httpd.embed = embed
    httpd.chat = chat
    httpd.count = count
    httpd.chat_model = chat_model
    httpd.lock = threading.Lock()
    print(f"http://{host}:{httpd.server_address[1]}")
    return httpd


def main():
    p = argparse.ArgumentParser(description="Local pamphlet page (docs/STRATEGY.md)")
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--embedding-model", required=True)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--chat-model", default=CHAT_MODEL)
    p.add_argument("--ollama-host", default=DEFAULT_HOST)
    p.add_argument("--chat-host", default=None)
    a = p.parse_args()
    chat_host = a.chat_host or a.ollama_host
    httpd = serve(
        a.data_root, a.embedding_model, a.host, a.port,
        lambda text: ollama_embed(a.ollama_host, a.embedding_model, text),
        lambda system, user: ollama_chat(chat_host, a.chat_model, user, system),
        lambda text: count_tokens(chat_host, a.chat_model, text),
        a.chat_model,
    )
    httpd.serve_forever()


if __name__ == "__main__":
    main()
