# Strategy

Status: active  
Date: 30 November 2026

You sit at the MacBook. Mane and Firmino are servers on the same wired LAN, and Tailscale also reaches both. Pingpong is not modified. There is one index, and it lives on Mane.

| Machine | What it does |
| --- | --- |
| MacBook | Browser client. You upload pamphlets and ask questions. No Ollama and no index. |
| Mane | RAG server. PDFs, OCR, embeddings, Chroma, retrieval, the small web page, and the first answers with `llama3.1:8b`. |
| Firmino | Answer server, switched on later. Only `qwen3:30b-a3b-instruct-2507-q4_K_M`. It keeps no copy of the pages. |

## Steps

1. In the MacBook browser, upload one pamphlet PDF to the page served by Mane. The upload returns at once.
2. Mane works in the background: extract each page, run local OCR on weak pages, keep one chunk per page. The MacBook can sleep.
3. Mane embeds those pages and stores them in Chroma on Mane.
4. In the browser, ask a question.
5. Mane embeds the question and retrieves the nearest pages. The page shows them first.
6. Mane’s 8B writes the answer from those pages. Later, Mane sends the same prompt to Firmino’s 30B.
7. The browser shows the answer with the file name and page number.

Until the Firmino switch, Firmino is idle for this project. Retrieval is judged before any answer is trusted.

## Flow

```mermaid
flowchart LR
  macbook[MacBook browser]
  mane[Mane: page, extract, OCR, embed, Chroma, retrieve]
  firmino[Firmino: 30B answer, later]
  macbook -->|Tailscale| mane
  mane -->|LAN or Tailscale, later| firmino
  firmino -->|answer| mane
  mane -->|answer and pages| macbook
```

## Rules of the split

- The page is built after the plain scripts of phases 1 to 5 work. It only wraps functions you have already run by hand. See D12.
- Services listen on localhost and the private network only. Never on the public internet. The page has no login, because the network is private.
- Mane and Firmino share a LAN, so Mane may call Firmino directly. Pick the path in the journal and check it with a measured request.
- Ollama on Mane is shared with Pingpong. Do not change Pingpong’s settings or its models. Pingpong sets the context length globally to 8192 tokens, and a longer prompt is cut silently, so measure the real prompt size in phase 5. Do not ask RAG questions while Pingpong is busy. A vision model for OCR would evict Pingpong’s models, so run that experiment when Pingpong is idle.
- Code is written in the repository. It runs on Mane, and later Firmino, where Cursor can run and check it. Pamphlet data stays out of the repository folder, and out of what a cloud-backed assistant can read. See constitution rule 16.
- Backups: keep the original PDFs and the stock note. The index and extracted text can be rebuilt.
