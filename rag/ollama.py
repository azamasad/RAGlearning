#!/usr/bin/env python3
"""Local Ollama calls. No API key. Host defaults to this machine."""

import json
import urllib.request

TIMEOUT = 600
DEFAULT_HOST = "http://127.0.0.1:11434"


def _post(host, path, payload):
    req = urllib.request.Request(
        host.rstrip("/") + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.load(resp)


def embed(host, model, text):
    try:
        data = _post(host, "/api/embed", {"model": model, "input": text})
        return data["embeddings"][0]
    except urllib.error.HTTPError:
        data = _post(host, "/api/embeddings", {"model": model, "prompt": text})
        return data["embedding"]


def count_tokens(host, model, text):
    data = _post(host, "/api/tokenize", {"model": model, "prompt": text})
    return len(data["tokens"])


def chat(host, model, user, system=None):
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": user})
    data = _post(host, "/api/chat", {"model": model, "messages": messages, "stream": False})
    return data["message"]["content"]
