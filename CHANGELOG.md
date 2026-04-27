# Changelog

## 0.2.0

- Markdown notes are chunked per heading; results show the heading path.
- BM25 and hybrid (reciprocal rank fusion) retrievers, `--retriever`.
  BM25 is now the default.
- Light stemmer and configurable stopwords (`--stopwords`, `ASK_STOPWORDS`).
- `.html` notes, `.askignore` patterns.
- Chat memory (`--memory N`) and `/help`, `/sources`, `/clear`.
- Warning when an answer cites a passage number that was not provided.
- `--json` output, `stats` command, colors (respects `NO_COLOR`).
- Retry with backoff on HTTP 429 and 5xx.
- Type hints, `Document`/`Chunk` dataclasses, pyproject, Makefile, CI.

## 0.1.0

- TF-IDF search, `ask`, `chat`, on-disk index cache.
