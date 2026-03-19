from __future__ import annotations

from pathlib import Path
import kagglehub


def download_dataset(dataset_handle: str) -> Path:
    """
    Download a Kaggle dataset with kagglehub and return the local directory.
    """
    dataset_path = kagglehub.dataset_download(dataset_handle)
    return Path(dataset_path)