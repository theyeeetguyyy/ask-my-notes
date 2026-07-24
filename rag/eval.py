"""Score retrievers against evals/questions.jsonl (hit@k and MRR)."""
import json
from typing import Dict, List, Tuple

QUESTIONS_FILE = "evals/questions.jsonl"
HARD_FILE = "evals/hard.jsonl"


def load_questions(path: str = QUESTIONS_FILE) -> List[dict]:
    """One JSON object per line with "question" and "source"."""
    questions = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
                item["question"], item["source"]
            except (ValueError, KeyError):
                raise ValueError(f"{path}:{lineno}: need a question and a source") from None
            questions.append(item)
    return questions


def first_rank(results, source: str) -> int:
    """1-based position of the first chunk from `source`, 0 when absent."""
    for rank, (_, chunk) in enumerate(results, start=1):
        if chunk.source == source:
            return rank
    return 0


def score(index, questions: List[dict], ks: Tuple[int, ...] = (1, 3, 5)) -> Dict[str, float]:
    """hit@k for each k plus mean reciprocal rank."""
    depth = max(ks)
    ranks = [first_rank(index.search(q["question"], k=depth), q["source"])
             for q in questions]
    n = len(ranks) or 1
    out = {f"hit@{k}": sum(1 for r in ranks if 0 < r <= k) / n for k in ks}
    out["mrr"] = sum(1 / r for r in ranks if r) / n
    return out


def misses(index, questions: List[dict], k: int = 3) -> List[dict]:
    """Questions whose expected source is not in the top k."""
    out = []
    for q in questions:
        rank = first_rank(index.search(q["question"], k=k), q["source"])
        if not rank:
            out.append(q)
    return out


def format_table(rows: Dict[str, Dict[str, float]]) -> str:
    """rows maps retriever name -> score dict."""
    if not rows:
        return ""
    columns = list(next(iter(rows.values())))
    lines = [f"{'retriever':<10}" + "".join(f"{c:>9}" for c in columns)]
    for name, scores in rows.items():
        lines.append(f"{name:<10}" + "".join(f"{scores[c]:>9.3f}" for c in columns))
    return "\n".join(lines)


def main(argv=None) -> None:
    import argparse
    from ask import build_index  # reuse the cache-aware loader
    from .retrievers import RETRIEVERS

    parser = argparse.ArgumentParser(prog="python -m rag.eval",
                                     description="hit@k / MRR for each retriever")
    parser.add_argument("--notes", action="append", default=None)
    parser.add_argument("--questions", default=QUESTIONS_FILE)
    parser.add_argument("--hard", action="store_true",
                        help="use the harder paraphrase set (evals/hard.jsonl)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--misses", action="store_true",
                        help="list questions the retriever got wrong at k=3")
    args = parser.parse_args(argv)

    questions = load_questions(HARD_FILE if args.hard else args.questions)
    rows = {}
    for name in sorted(RETRIEVERS):
        rows[name] = score(build_index(args.notes or ["notes"], name), questions)
    if args.misses:
        for name in sorted(RETRIEVERS):
            index = build_index(args.notes or ["notes"], name)
            for q in misses(index, questions):
                print(f"{name}: {q['question']!r} (wanted {q['source']})")
        return
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print(f"{len(questions)} questions")
        print(format_table(rows))


if __name__ == "__main__":
    main()
