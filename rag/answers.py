"""Cache model answers on disk so repeated questions are free."""
import hashlib
import json

ANSWER_CACHE_FILE = ".answer_cache.json"


def answer_key(question, context):
    h = hashlib.sha256()
    h.update(question.encode("utf-8"))
    h.update(b"\0")
    h.update(context.encode("utf-8"))
    return h.hexdigest()
