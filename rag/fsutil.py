"""Small file helpers."""
import json
import os
import tempfile


def write_json_atomic(path: str, data) -> None:
    """Write json to a temp file next to `path`, then rename over it, so a
    crash or a second process never sees half a file."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
