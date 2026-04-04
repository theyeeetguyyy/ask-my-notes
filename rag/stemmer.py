"""Porter-lite stemmer: strips a few common English suffixes.

Not a real Porter implementation, just enough that "commits", "committing"
and "committed" end up near each other.
"""

# longest first so "ational" wins over "al"
_SUFFIXES = (
    ("ations", "ate"),
    ("ation", "ate"),
    ("ingly", ""),
    ("ement", ""),
    ("ness", ""),
    ("ings", ""),
    ("ing", ""),
    ("edly", ""),
    ("ies", "y"),
    ("ied", "y"),
    ("ed", ""),
    ("ly", ""),
    ("s", ""),
)


def stem(word: str) -> str:
    if len(word) <= 3 or not word.isalpha():
        return word
    if word.endswith(("sses", "xes", "ches", "shes", "zes")):
        return word[:-2]
    if word.endswith(("ss", "us", "is")):
        return word
    for suffix, repl in _SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)] + repl
            break
    # collapse a doubled final consonant: "committ" -> "commit"
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "aeiouls":
        word = word[:-1]
    return word
