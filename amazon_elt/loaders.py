from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator
import duckdb


FILE_TO_TABLE = {
    "Books_5.json": "raw.books_reviews_raw",
    "CDs_and_Vinyl_5.json": "raw.cds_vinyl_reviews_raw",
    "Movies_and_TV_5.json": "raw.movies_tv_reviews_raw",
}


def chunked(iterable, size: int):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def iter_json_lines(file_path: Path) -> Iterator[dict]:
    """
    Dataset files are JSON Lines:
    one JSON object per line.
    """
    with file_path.open("r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON in file={file_path}, line={line_number}"
                ) from exc


def find_source_files(dataset_dir: Path) -> dict[str, Path]:
    """
    Find the exact 3 source files anywhere under the downloaded dataset directory.
    """
    found: dict[str, Path] = {}

    for path in dataset_dir.rglob("*.json"):
        if path.name in FILE_TO_TABLE:
            found[path.name] = path

    missing = [name for name in FILE_TO_TABLE if name not in found]
    if missing:
        raise FileNotFoundError(
            f"Missing expected source files: {missing}. Found: {sorted(found.keys())}"
        )

    return found


def load_jsonl_to_raw(
    con: duckdb.DuckDBPyConnection,
    file_path: Path,
    target_table: str,
    batch_size: int = 100,
) -> int:
    """
    Load one JSONL file into one raw table in batches.
    """
    insert_sql = f"""
        INSERT INTO {target_table} (source_file, payload)
        VALUES (?, ?::JSON)
    """

    inserted = 0

    for batch in chunked(iter_json_lines(file_path), batch_size):
        rows = [
            (file_path.name, json.dumps(obj, ensure_ascii=False))
            for obj in batch
        ]
        con.executemany(insert_sql, rows)
        inserted += len(rows)

    return inserted


def load_all_raw_tables(
    con: duckdb.DuckDBPyConnection,
    dataset_dir: Path,
    batch_size: int = 100,
) -> dict[str, int]:
    """
    Load all 3 JSON files into their matching raw tables.
    Returns inserted row counts by source filename.
    """
    source_files = find_source_files(dataset_dir)
    inserted_counts: dict[str, int] = {}

    for file_name, table_name in FILE_TO_TABLE.items():
        file_path = source_files[file_name]
        inserted_counts[file_name] = load_jsonl_to_raw(
            con=con,
            file_path=file_path,
            target_table=table_name,
            batch_size=batch_size,
        )

    return inserted_counts