from __future__ import annotations

import argparse
from pathlib import Path
from pydantic import ValidationError

from .config import Settings
from .pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Amazon ELT pipeline using Python and DuckDB"
    )
    parser.add_argument(
        "--dataset-handle",
        default="ngugimacharia/amazon",
        help="Kaggle dataset handle in owner/dataset format",
    )
    parser.add_argument(
        "--database-path",
        default="amazon.duckdb",
        help="Path to DuckDB database file",
    )
    parser.add_argument(
        "--batch-size",
        default=100,
        type=int,
        help="Batch size for raw ingestion",
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="Optional local dataset directory to skip Kaggle download",
    )

    args = parser.parse_args()

    try:
        settings = Settings(
            dataset_handle=args.dataset_handle,
            database_path=Path(args.database_path),
            batch_size=args.batch_size,
            data_dir=Path(args.data_dir) if args.data_dir else None,
        )
    except ValidationError as exc:
        print(exc)
        raise SystemExit(2) from exc

    run_pipeline(settings)