# ask-my-notes

Ask questions about a folder of `.md` / `.txt` / `.html` notes from the command line.

Retrieval-augmented generation (RAG) means finding the passages most relevant
to a question first, then handing only those to a language model to answer from.
That keeps answers grounded in your own notes instead of the model's memory.

Pure Python 3 standard library. No pip installs.

## How it works

1. **Load**: every `.md` and `.txt` file under the notes folder is read.
2. **Chunk**: markdown notes are split by heading first, then each section into
   ~120 word chunks with ~30 words of overlap, preferring paragraph boundaries.
   Every chunk remembers its heading path (`Git basics > Undoing things`).
3. **Index**: a hand-written TF-IDF index (smoothed idf, L2-normalised sparse
   vectors) is built. It is cached in `.index_cache.json` and rebuilt when any
   note's modification time changes. Chunks are cached per file in
   `.chunk_cache.json`, so after an edit only that file is re-read and re-chunked.
4. **Retrieve**: the query is vectorised the same way and chunks are ranked by
   cosine similarity (tfidf), Okapi BM25 (default), or a reciprocal-rank-fusion mix of both
   (`--retriever hybrid`).
5. **Generate**: the top chunks are numbered `[1]..[k]` and sent to the Claude
   Messages API, which is told to answer only from them and cite `[n]`.

Without `ANTHROPIC_API_KEY` it falls back to printing the top passages with
their source files.

## Usage

```
python ask.py search "how do I undo a commit"      # retrieval only, no API key needed
python ask.py ask "which status code means rate limited?"
python ask.py chat                                  # interactive, empty line to quit
python ask.py --retriever tfidf search "429"         # bm25 (default), tfidf or hybrid
python ask.py --json search "tmux"                  # machine-readable output
python ask.py stats                                 # index statistics
python ask.py --notes ~/my-notes ask "what did I write about sleep?"
python ask.py ask "pasta tips" -k 6                 # use 6 passages (also --top-k)
python ask.py ask --stream "how do I rebase?"       # print the answer as it arrives
python ask.py ask --no-cache "pasta tips"           # skip the answer cache
python ask.py -v search "tmux"                      # log cache hits and timings to stderr
python ask.py clear-cache                           # delete index/answer caches
python ask.py --tag devops search "pods"            # only notes tagged devops
python ask.py --since 7d search "meeting"           # only notes edited in the last week
python ask.py tags                                  # list tags and how many notes use them
```

### Frontmatter and tags

A `.md` or `.txt` note can start with a small header between `---` lines:

```
---
title: Sleep habits
tags: [health, routine]
---
```

`tags` may be `[a, b]`, `a, b` or a `- item` block list. The header is not
indexed as text. `title` becomes the heading of notes that have none, and
`--tag` (repeatable, matches any) keeps only notes carrying one of the tags.
`--since` takes `12h`, `7d`, `2w` or `YYYY-MM-DD` and compares against the
file's modification time.

Run the tests:

```
python -m unittest discover -s tests
```

## Web UI

```
python ask.py serve            # http://127.0.0.1:8000/
python ask.py serve --port 9000
```

One page with a search box. "Search" shows the matching passages, "Ask" also
sends them to the model when `ANTHROPIC_API_KEY` is set. The JSON endpoints are
`GET /api/search?q=...&k=4`, `GET /api/stats` and `POST /api/ask` with
`{"question": "..."}`. It binds to localhost only unless you pass `--host`.

## Evaluating retrieval

`evals/questions.jsonl` has questions and the note that should answer each:

```
python -m rag.eval             # hit@1/3/5 and MRR for tfidf, bm25 and hybrid
python -m rag.eval --misses    # which questions each retriever got wrong
```

Add your own lines when you add notes, it is the quickest way to notice that a
tokenizer change made something worse.

## Configuration

Put an `ask.toml` next to where you run the tool (see `ask.toml.example`):

```toml
notes = ["notes", "~/work-notes"]
retriever = "hybrid"
k = 5
```

Command line flags beat environment variables, which beat `ask.toml`.
With more than one notes folder, paths in results get the folder name as a
prefix (`work-notes/todo.md`). Needs Python 3.11+ for `tomllib`; on older
versions the file is ignored.

## Environment variables

| Variable | Meaning | Default |
| --- | --- | --- |
| `ANTHROPIC_API_KEY` | API key; if unset, retrieval-only mode | unset |
| `ASK_MODEL` | model name sent to the API | `claude-sonnet-5-5` |
| `ASK_STOPWORDS` | file with extra stopwords | unset |
| `ASK_NOTES` | note folders, separated like `PATH` | `notes` |
| `ASK_RETRIEVER` | tfidf, bm25 or hybrid | bm25 |
| `ASK_K` | passages per question | 4 |
| `NO_COLOR` | disable ANSI colors | unset |

## Layout

```
ask.py            CLI (search / ask / chat)
rag/loader.py     read notes from disk
rag/chunker.py    split text into overlapping chunks
rag/text.py       tokenizer and stopwords
rag/index.py      TF-IDF index and cosine search
rag/bm25.py       BM25 index
rag/retrievers.py pick a retriever by name
rag/sections.py   split markdown by heading
rag/cache.py      on-disk index cache
rag/prompt.py     system prompt and context formatting
rag/hybrid.py     reciprocal rank fusion of tfidf + bm25
rag/stemmer.py    light suffix stripping
rag/htmltext.py   html -> text
rag/chat.py       chat memory and slash commands
rag/citations.py  check [n] citations
rag/output.py     colors and formatting
docs/             architecture notes
rag/llm.py        Claude API client (urllib, streaming)
rag/sse.py        server-sent events parser
rag/chunkcache.py per-file chunk cache
rag/answers.py    answer cache
rag/config.py     ask.toml and env settings
rag/server.py     web UI (http.server) and rag/web/index.html
rag/eval.py       hit@k / MRR scoring, python -m rag.eval
rag/stats.py      index statistics
evals/            eval questions
notes/            sample notes
tests/            unittest suite
```
