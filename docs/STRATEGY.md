# Strategy

Status: active  
Date: 30 November 2026

You sit at the MacBook. Mane and Firmino are servers. Tailscale is the only path between them. Pingpong is left unchanged. There is one index, and it lives on Mane.

| Machine | What it does |
| --- | --- |
| MacBook | Client only. You copy pamphlets and ask questions over Tailscale. No Ollama and no index. |
| Mane | RAG server. PDFs, OCR, embeddings, Chroma, retrieval, and the first answers with `llama3.1:8b`. |
| Firmino | Answer server, switched on later. Only `qwen3:30b-a3b-instruct-2507-q4_K_M`. It does not keep a second copy of the pages. |

## Steps

1. From the MacBook, copy one pamphlet onto Mane over Tailscale.
2. Mane extracts each page, runs local OCR on weak pages, and keeps one chunk per page.
3. Mane embeds those pages and stores them in Chroma on Mane.
4. From the MacBook, ask Mane a question.
5. Mane embeds the question and retrieves the nearest pages.
6. Mane’s 8B writes the answer from those pages. Later, Mane sends that same prompt to Firmino’s 30B instead.
7. The MacBook shows the answer with the file name and the page number.

Until step 6’s later switch, Firmino is idle for this project. Retrieval is judged on Mane before any answer is trusted.

## Flow

```mermaid
flowchart LR
  macbook[MacBook]
  mane[Mane: extract, embed, Chroma, retrieve]
  firmino[Firmino: 30B answer, later]
  macbook -->|Tailscale| mane
  mane -->|Tailscale, later| firmino
  firmino -->|answer| mane
  mane -->|answer and page| macbook
```

Ollama on Mane and Firmino is reachable on localhost and over your tailnet. It is not open to the public internet. The MacBook reaches the RAG work on Mane by SSH until a small interface exists, and that interface, when it exists, stays on the tailnet too.
