"""File and directory utility functions."""

from pathlib import Path
from typing import Union
from src.common.exceptions import DatasetNotFoundException


def ensure_directory_exists(dir_path: Union[str, Path]) -> Path:
    """Ensure that a directory exists, creating parent directories if necessary."""
    path = Path(dir_path)
    path.mkdir(parents=True, exist_ok=True)
    return path


ensure_directory = ensure_directory_exists


def check_file_exists(file_path: Union[str, Path], raise_if_missing: bool = False) -> bool:
    """Check if a file exists. Optionally raise DatasetNotFoundException if missing."""
    path = Path(file_path)
    exists = path.exists() and path.is_file()
    if not exists and raise_if_missing:
        raise DatasetNotFoundException(str(file_path))
    return exists


def check_directory_exists(dir_path: Union[str, Path], raise_if_missing: bool = False) -> bool:
    """Check if a directory exists. Optionally raise DatasetNotFoundException if missing."""
    path = Path(dir_path)
    exists = path.exists() and path.is_dir()
    if not exists and raise_if_missing:
        raise DatasetNotFoundException(str(dir_path))
    return exists
