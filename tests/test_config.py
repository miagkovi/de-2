from pathlib import Path
import pytest
from pydantic import ValidationError

from config import Settings


def test_valid_settings():
    s = Settings(
        dataset_handle="ngugimacharia/amazon",
        database_path=Path("amazon.duckdb"),
        batch_size=100,
    )
    assert s.batch_size == 100


@pytest.mark.parametrize("value", ["amazon", "owner/dataset/x", "/dataset", "owner/"])
def test_invalid_dataset_handle(value):
    with pytest.raises(ValidationError):
        Settings(
            dataset_handle=value,
            database_path=Path("amazon.duckdb"),
            batch_size=100,
        )


def test_invalid_batch_size():
    with pytest.raises(ValidationError):
        Settings(
            dataset_handle="ngugimacharia/amazon",
            database_path=Path("amazon.duckdb"),
            batch_size=0,
        )


def test_invalid_database_suffix():
    with pytest.raises(ValidationError):
        Settings(
            dataset_handle="ngugimacharia/amazon",
            database_path=Path("amazon.db"),
            batch_size=100,
        )