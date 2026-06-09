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
