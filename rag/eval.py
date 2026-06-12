"""Score retrievers against evals/questions.jsonl (hit@k and MRR)."""
import json
from typing import Dict, List, Tuple

QUESTIONS_FILE = "evals/questions.jsonl"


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
