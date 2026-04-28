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

## Not done yet

- streaming answers, answer cache, incremental index updates
- ask.toml config, multiple note folders
- eval script and web UI
