"""CSV Data Loader implementation with pandas and stdlib csv fallback."""

import csv
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

from src.loaders.base import BaseDataLoader
from src.common.exceptions import DatasetNotFoundException, LoaderError
from src.utils.logger import get_logger

logger = get_logger("CSVDataLoader")


class CSVDataLoader(BaseDataLoader):
    """Concrete data loader for reading read-only CSV dataset files."""

    def validate_exists(self, filename: str) -> bool:
        """Verify if a specific CSV dataset file exists inside the dataset directory."""
        file_path = self.dataset_dir / filename
        return file_path.exists() and file_path.is_file()

    def load(self, filename: str, **kwargs: Any) -> Any:
        """Load CSV file into a DataFrame (if pandas available) or List[Dict] (stdlib fallback)."""
        file_path = self.dataset_dir / filename

        if not self.validate_exists(filename):
            logger.error(f"Cannot load dataset: File missing at {file_path}")
            raise DatasetNotFoundException(str(file_path))

        try:
            logger.info(f"Loading dataset file: {filename} from {self.dataset_dir}")
            if HAS_PANDAS:
                df = pd.read_csv(file_path, **kwargs)
                logger.info(f"Successfully loaded {filename} ({len(df)} rows, {len(df.columns)} columns)")
                return df
            else:
                with open(file_path, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    records = list(reader)
                logger.info(f"Successfully loaded {filename} using stdlib csv ({len(records)} records)")
                return records
        except Exception as e:
            logger.error(f"Error reading CSV file {filename}: {str(e)}")
            raise LoaderError(f"Failed to load dataset file {filename}: {str(e)}")

    def get_schema_summary(self, filename: str) -> Dict[str, Any]:
        """Extract column schema and summary metadata for an uploaded dataset CSV."""
        data = self.load(filename)
        if HAS_PANDAS and isinstance(data, pd.DataFrame):
            return {
                "filename": filename,
                "columns": list(data.columns),
                "dtypes": {col: str(dtype) for col, dtype in data.dtypes.items()},
                "sample_row_count": len(data),
            }
        elif isinstance(data, list):
            columns = list(data[0].keys()) if data else []
            return {
                "filename": filename,
                "columns": columns,
                "sample_row_count": len(data),
            }
        return {"filename": filename, "status": "empty_or_unknown"}
