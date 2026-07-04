# Architecture

```
notes/ --> loader --> chunker --> retriever --> prompt --> llm --> answer
             |           |            |
        .askignore   sections     tfidf | bm25 | hybrid
         html->text   (headings)
```

## Pipeline

1. `rag/loader.py` walks the notes folder (`iter_note_files`), applies
   `.askignore` patterns (fnmatch against the relative path and the file name,
   a trailing `/` means a directory) and returns `Document(path, text)`.
   `.html` files go through `rag/htmltext.py` first, which turns headings into
   markdown `#` lines.
2. `rag/sections.py` splits markdown at headings (ignoring `#` inside code
   fences) and records the heading path. `rag/chunker.py` cuts each section
   into ~120 word `Chunk(source, id, text, heading)` objects with overlap.
3. A retriever from `rag/retrievers.py` ranks chunks:
   - `tfidf` (`rag/index.py`): cosine over L2-normalised sparse vectors
   - `bm25` (`rag/bm25.py`): Okapi BM25, k1=1.5, b=0.75 (default)
   - `hybrid` (`rag/hybrid.py`): reciprocal rank fusion of the two
   All of them tokenize with `rag/text.py` (lowercase, stopwords, `rag/stemmer.py`).
4. `rag/prompt.py` numbers the top chunks `[1]..[k]`; `rag/llm.py` sends them to
   the Claude Messages API (urllib, retries 429/5xx with backoff).
5. `rag/citations.py` checks the answer only cites numbers that exist.

## Cache

`rag/cache.py` stores the built retriever in `.index_cache.json` together with
file mtimes, the retriever name, the stopword signature and `CACHE_VERSION`.
Any mismatch means a rebuild. Bump `CACHE_VERSION` whenever tokenizing or
chunking changes.

## Chat

`rag/chat.py` holds `ChatSession`: the last N question/answer turns (sent as
earlier messages) plus the last retrieved passages for `/sources`.

## Chunk cache

`rag/chunkcache.py` keeps `{path: {mtime, chunks}}` in `.chunk_cache.json`. When
the index cache is stale only files whose mtime moved are read and chunked
again; the retriever itself is rebuilt from the full chunk list (cheap compared
to reading and splitting files). Changing chunk size or overlap invalidates it.

## Streaming

`rag/llm.py:stream_complete` sends `"stream": true` and feeds the response to
`rag/sse.py`, which yields text deltas. Retries only apply while connecting.

## Web UI

`rag/server.py` is a `ThreadingHTTPServer` with `GET /`, `/api/search`,
`/api/stats` and `POST /api/ask`. The page in `rag/web/index.html` is plain
html and fetch, no build step.

## Eval

`rag/eval.py` reads `evals/questions.jsonl`, searches each question and reports
hit@k (expected source in the top k) and MRR per retriever.
