#!/usr/bin/env python3
"""ask-my-notes command line entry point."""
import argparse
import json
import logging
import os
import sys
import time

from rag.answers import answer_key, get_answer, put_answer
from rag.cache import clear_caches, load_cached, save_cache
from rag.chat import ChatSession
from rag.chunkcache import chunks_for
from rag.filters import filter_by_tags, filter_since, parse_since
from rag.config import load_config, resolve
from rag.loader import note_paths
from rag.mmr import mmr_rerank
from rag.citations import invalid_citations
from rag.retrievers import DEFAULT_RETRIEVER, RETRIEVERS, build_retriever
from rag.llm import DEFAULT_MODEL, LLMError, complete, have_api_key, stream_complete
from rag.output import format_passages, location, paint, results_as_dicts
from rag.server import serve
from rag.stats import index_stats, tag_counts
from rag.prompt import SYSTEM, build_user_prompt
from rag.text import read_stopword_file, set_stopwords
__version__ = "0.3.0-dev"
log = logging.getLogger("ask")


def build_index(folders, retriever: str = DEFAULT_RETRIEVER):
    if isinstance(folders, str):
        folders = [folders]
    for folder in folders:
        if not os.path.isdir(folder):
            sys.exit(f"notes folder {folder!r} does not exist")
    cached = load_cached(folders, retriever)
    if cached:
        log.info("index cache hit (%s, %d chunks)", retriever, len(cached.chunks))
        return cached
    chunks, reused, rechunked = chunks_for(folders)
    if not chunks:
        sys.exit(f"no notes found in {', '.join(map(repr, folders))}")
    log.info("chunks: %d files reused, %d re-chunked", reused, rechunked)
    index = build_retriever(retriever, chunks)
    save_cache(folders, index, retriever)
    return index


def cmd_search(args):
    index = build_index(args.notes, args.retriever)
    results = search_filtered(index, args, args.query)
    if args.json:
        print(json.dumps(results_as_dicts(results), indent=2))
        return
    if not results:
        print("no matches")
        return
    print_passages(results)


def timed_search(index, query, k):
    start = time.perf_counter()
    results = index.search(query, k=k)
    log.info("search: %d hits in %.1f ms", len(results),
             (time.perf_counter() - start) * 1000)
    return results


def search_filtered(index, args, query):
    """Search, then apply --tag / --since / --diverse. Oversamples so the
    filters still leave about k results."""
    tags = getattr(args, "tag", None) or []
    since = getattr(args, "since", None)
    diverse = getattr(args, "diverse", False)
    if not tags and since is None and not diverse:
        return timed_search(index, query, args.k)
    pool = max(args.k * 10, 50) if (tags or since is not None) else args.k * 3
    results = timed_search(index, query, pool)
    results = filter_by_tags(results, tags)
    if since is not None:
        mtimes = {key: os.path.getmtime(path)
                  for key, path in note_paths(args.notes).items()}
        results = filter_since(results, since, mtimes)
    if diverse:
        return mmr_rerank(results, args.k, args.mmr_lambda)
    return results[:args.k]


def print_passages(results):
    print(format_passages(results))


def warn_bad_citations(answer, num_sources):
    bad = invalid_citations(answer, num_sources)
    if bad:
        nums = ", ".join(f"[{n}]" for n in bad)
        print(paint(f"warning: answer cites {nums} but only {num_sources} "
                    "passages were provided", "yellow"), file=sys.stderr)


def answer_for(question, results, use_cache=True):
    """Ask the model, reusing a cached answer when the same context came up."""
    prompt = build_user_prompt(question, results)
    key = answer_key(question, prompt, os.environ.get("ASK_MODEL", DEFAULT_MODEL))
    if use_cache:
        hit = get_answer(key)
        if hit is not None:
            log.info("answer cache hit")
            return hit
    log.info("asking the model (%d chars of prompt)", len(prompt))
    answer = complete(SYSTEM, prompt)
    if use_cache:
        put_answer(key, answer)
    return answer


def stream_answer(question, results, use_cache=True, history=None):
    """Print the answer as it arrives and return the full text."""
    prompt = build_user_prompt(question, results)
    key = answer_key(question, prompt, os.environ.get("ASK_MODEL", DEFAULT_MODEL))
    if use_cache and not history:
        hit = get_answer(key)
        if hit is not None:
            print(hit)
            return hit
    pieces = []
    for piece in stream_complete(SYSTEM, prompt, history=history):
        print(piece, end="", flush=True)
        pieces.append(piece)
    print()
    answer = "".join(pieces)
    if use_cache and not history:
        put_answer(key, answer)
    return answer


def cmd_stats(args):
    index = build_index(args.notes, args.retriever)
    info = {
        "notes_folders": ", ".join(args.notes),
        "retriever": args.retriever,
        **index_stats(index),
    }
    if args.json:
        print(json.dumps(info, indent=2))
        return
    for key, value in info.items():
        print(f"{key.replace('_', ' '):>22}: {value}")


def cmd_tags(args):
    index = build_index(args.notes, args.retriever)
    counts = tag_counts(index)
    if args.json:
        print(json.dumps(counts, indent=2))
        return
    if not counts:
        print("no tags found (add a `tags: [a, b]` header to a note)")
    for tag, n in counts.items():
        print(f"{n:>3}  {tag}")


def cmd_cache(args):
    removed = clear_caches()
    if not removed:
        print("nothing to clear")
    for path in removed:
        print(f"removed {path}")


def print_sources(results):
    print("\nSources:")
    for n, (_, chunk) in enumerate(results, start=1):
        print(f"  [{n}] {paint(location(chunk), 'cyan')}")


def cmd_ask(args):
    index = build_index(args.notes, args.retriever)
    results = search_filtered(index, args, args.question)
    if not results:
        if args.json:
            print(json.dumps({"question": args.question, "answer": None, "sources": []}))
        else:
            print("no matching notes found")
        return
    if not have_api_key() and args.json:
        print(json.dumps({"question": args.question, "answer": None,
                          "sources": results_as_dicts(results)}, indent=2))
        return
    if not have_api_key():
        print("(ANTHROPIC_API_KEY not set, showing top passages only)\n")
        print_passages(results)
        return
    try:
        if args.stream and not args.json:
            answer = stream_answer(args.question, results, not args.no_cache)
            warn_bad_citations(answer, len(results))
            print_sources(results)
            return
        answer = answer_for(args.question, results, not args.no_cache)
    except LLMError as e:
        sys.exit(f"error: {e}")
    if args.json:
        print(json.dumps({"question": args.question, "answer": answer,
                          "sources": results_as_dicts(results)}, indent=2))
        return
    print(answer)
    warn_bad_citations(answer, len(results))
    print("\nSources:")
    for n, (_, chunk) in enumerate(results, start=1):
        print(f"  [{n}] {paint(location(chunk), 'cyan')}")


def cmd_serve(args):
    index = build_index(args.notes, args.retriever)
    answer_fn = None
    if have_api_key():
        answer_fn = lambda question, results: answer_for(question, results)
    else:
        print("(ANTHROPIC_API_KEY not set, the page will only show passages)")
    serve(index, args.host, args.port, answer_fn)


def cmd_chat(args):
    index = build_index(args.notes, args.retriever)
    session = ChatSession(args.memory)
    print("Ask about your notes. /help for commands, empty line or 'exit' to quit.")
    while True:
        try:
            question = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not question or question.lower() in ("exit", "quit"):
            break
        output = session.run_command(question)
        if output is not None:
            print(output + "\n")
            continue
        results = search_filtered(index, args, question)
        if not results:
            print("no matching notes found\n")
            continue
        session.last_results = results
        if not have_api_key():
            print_passages(results)
            continue
        try:
            if args.stream:
                answer = stream_answer(question, results, history=session.history_messages())
            else:
                answer = complete(SYSTEM, build_user_prompt(question, results),
                                  history=session.history_messages())
                print(answer)
        except LLMError as e:
            print(f"error: {e}")
            continue
        session.remember(question, answer)
        warn_bad_citations(answer, len(results))
        print()


def positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def unit_float(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if not 0 <= value <= 1:
        raise argparse.ArgumentTypeError("must be between 0 and 1")
    return value


def since_arg(text: str) -> float:
    try:
        return parse_since(text)
    except ValueError as e:
        raise argparse.ArgumentTypeError(str(e)) from None


def main() -> None:
    settings = resolve(load_config())
    parser = argparse.ArgumentParser(description="Ask questions about your notes.")
    parser.add_argument("--notes", action="append", metavar="DIR",
                        help="folder with notes (repeat for several)")
    parser.add_argument("--retriever", choices=sorted(RETRIEVERS),
                        default=settings["retriever"] or DEFAULT_RETRIEVER,
                        help="ranking method")
    parser.add_argument("--stopwords", metavar="FILE",
                        default=os.environ.get("ASK_STOPWORDS") or settings["stopwords"],
                        help="extra stopwords, one per line")
    parser.add_argument("--json", action="store_true",
                        help="machine-readable output (search and ask)")
    parser.add_argument("--tag", action="append", metavar="TAG",
                        help="only notes with this frontmatter tag (repeatable)")
    parser.add_argument("--since", metavar="WHEN", type=since_arg,
                        help="only notes modified since 7d, 12h, 2w or YYYY-MM-DD")
    parser.add_argument("--diverse", action="store_true",
                        help="rerank with MMR so near-duplicate passages are skipped")
    parser.add_argument("--mmr-lambda", type=unit_float, default=0.7, metavar="L",
                        help="relevance vs variety for --diverse, 0..1 (default 0.7)")
    parser.add_argument("--version", action="version", version=f"ask-my-notes {__version__}")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="log what the tool is doing to stderr")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("search", help="show the best matching passages")
    p.add_argument("query")
    p.add_argument("-k", "--top-k", dest="k", type=positive_int, default=settings["k"],
                   help="number of passages")
    p.set_defaults(func=cmd_search)

    a = sub.add_parser("ask", help="answer a question using the notes")
    a.add_argument("question")
    a.add_argument("-k", "--top-k", dest="k", type=positive_int, default=settings["k"],
                   help="number of passages")
    a.add_argument("--stream", action="store_true",
                   help="print the answer as it is generated")
    a.add_argument("--no-cache", action="store_true",
                   help="do not read or write the answer cache")
    a.set_defaults(func=cmd_ask)

    st = sub.add_parser("stats", help="show index statistics")
    st.set_defaults(func=cmd_stats)

    tg = sub.add_parser("tags", help="list frontmatter tags and note counts")
    tg.set_defaults(func=cmd_tags)

    ca = sub.add_parser("clear-cache", help="delete the index and answer caches")
    ca.set_defaults(func=cmd_cache)

    sv = sub.add_parser("serve", help="small web UI on localhost")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8000)
    sv.set_defaults(func=cmd_serve)

    c = sub.add_parser("chat", help="interactive question loop")
    c.add_argument("-k", "--top-k", dest="k", type=positive_int, default=settings["k"],
                   help="number of passages")
    c.add_argument("--stream", action="store_true",
                   help="print answers as they are generated")
    c.add_argument("--memory", type=int, default=settings["memory"], metavar="N",
                   help="remember the last N turns (0 = none)")
    c.set_defaults(func=cmd_chat)

    args = parser.parse_args()
    args.notes = args.notes or settings["notes"]
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING,
                        format="%(message)s")
    if args.stopwords:
        try:
            set_stopwords(read_stopword_file(args.stopwords))
        except OSError as e:
            sys.exit(f"cannot read stopwords file: {e}")
    args.func(args)


if __name__ == "__main__":
    main()
