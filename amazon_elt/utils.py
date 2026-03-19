from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator


def iter_json_objects(file_path: Path) -> Iterator[dict]:
    """
    Supports:
    - JSON Lines (one object per line)
    - JSON array of objects
    """
    text = file_path.read_text(encoding="utf-8").strip()
    if not text:
        return

    if text.startswith("["):
        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError(f"{file_path} starts with '[' but is not a JSON array")
        for item in data:
            if isinstance(item, dict):
                yield item
    else:
        with file_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                yield json.loads(line)


def chunked(iterable, size: int):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch