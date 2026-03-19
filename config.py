from __future__ import annotations

from pathlib import Path
from pydantic import BaseModel, Field, field_validator


class Settings(BaseModel):
    dataset_handle: str = Field(default="ngugimacharia/amazon")
    database_path: Path = Field(default=Path("amazon.duckdb"))
    batch_size: int = Field(default=100)
    data_dir: Path | None = None

    @field_validator("dataset_handle")
    @classmethod
    def validate_dataset_handle(cls, value: str) -> str:
        if "/" not in value or value.count("/") != 1:
            raise ValueError("dataset_handle must look like 'owner/dataset'")
        owner, dataset = value.split("/")
        if not owner.strip() or not dataset.strip():
            raise ValueError("dataset_handle must contain non-empty owner and dataset")
        return value

    @field_validator("batch_size")
    @classmethod
    def validate_batch_size(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("batch_size must be > 0")
        return value

    @field_validator("database_path")
    @classmethod
    def validate_database_path(cls, value: Path) -> Path:
        if value.suffix != ".duckdb":
            raise ValueError("database_path must end with .duckdb")
        return value