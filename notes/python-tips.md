# Python tips

- Use `enumerate(items, start=1)` instead of keeping a manual counter.
- `collections.Counter` is great for counting words or tokens.
- Prefer f-strings for formatting: `f"{name}: {value:.2f}"`.
- Use `pathlib.Path` for file paths, it reads better than string joins.
- A list comprehension is fine for one transformation; if it needs two nested loops and a condition, write a normal loop.
- Never use a mutable default argument like `def f(x, items=[])`. Use `None` and create the list inside.
- `python -m venv .venv` creates a virtual environment, and `python -m unittest` runs tests with no extra packages.
- `sorted(data, key=lambda r: r["score"], reverse=True)` sorts records by a field.
