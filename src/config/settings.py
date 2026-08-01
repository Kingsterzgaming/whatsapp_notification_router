"""Configuration management module with standard library fallback."""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field

from src.common.exceptions import ConfigurationError

# Optional import for dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Optional import for yaml
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


@dataclass
class Settings:
    """Application Settings class with configurable dataset and system paths."""

    app_name: str = "WhatsApp Message Notification Router"
    environment: str = os.getenv("APP_ENV", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # Base Root Directory
    root_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent)

    # Configurable Paths
    dataset_dir: Path = field(default=Path("dataset"))
    media_dir: Path = field(default=Path("dataset/media"))
    output_dir: Path = field(default=Path("dataset/output"))
    log_dir: Path = field(default=Path("logs"))
    prompts_dir: Path = field(default=Path("prompts"))
    config_dir: Path = field(default=Path("configs"))

    # API Keys
    gemini_api_key: Optional[str] = field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))

    def __post_init__(self):
        """Resolve all relative paths to absolute paths relative to root_dir."""
        self.dataset_dir = self._resolve_path(os.getenv("DATASET_DIR", str(self.dataset_dir)))
        self.media_dir = self._resolve_path(os.getenv("MEDIA_DIR", str(self.media_dir)))
        self.output_dir = self._resolve_path(os.getenv("OUTPUT_DIR", str(self.output_dir)))
        self.log_dir = self._resolve_path(os.getenv("LOG_DIR", str(self.log_dir)))
        self.prompts_dir = self._resolve_path(os.getenv("PROMPTS_DIR", str(self.prompts_dir)))
        self.config_dir = self._resolve_path(os.getenv("CONFIG_DIR", str(self.config_dir)))

    def _resolve_path(self, path_str: str) -> Path:
        """Resolve a string path to an absolute Path object."""
        path = Path(path_str)
        if not path.is_absolute():
            return (self.root_dir / path).resolve()
        return path.resolve()

    @classmethod
    def load_from_yaml(cls, yaml_path: Optional[str] = None) -> "Settings":
        """Load configuration from a YAML or JSON file."""
        settings = cls()
        config_file = Path(yaml_path) if yaml_path else settings.config_dir / "config.yaml"

        if config_file.exists():
            try:
                config_data: Dict[str, Any] = {}
                with open(config_file, "r", encoding="utf-8") as f:
                    if HAS_YAML:
                        config_data = yaml.safe_load(f) or {}
                    else:
                        # Fallback parsing for simple key-value YAML structure
                        content = f.read()
                        for line in content.splitlines():
                            line = line.strip()
                            if ":" in line and not line.startswith("#"):
                                k, v = line.split(":", 1)
                                k = k.strip()
                                v = v.strip().strip('"').strip("'")
                                if v:
                                    config_data[k] = v

                app_cfg = config_data.get("app", {}) if isinstance(config_data.get("app"), dict) else {}
                if "name" in app_cfg:
                    settings.app_name = app_cfg["name"]
                if "environment" in app_cfg:
                    settings.environment = app_cfg["environment"]
                if "log_level" in app_cfg:
                    settings.log_level = app_cfg["log_level"]

                paths_cfg = config_data.get("paths", {}) if isinstance(config_data.get("paths"), dict) else {}
                if "dataset_dir" in paths_cfg:
                    settings.dataset_dir = settings._resolve_path(paths_cfg["dataset_dir"])
                if "media_dir" in paths_cfg:
                    settings.media_dir = settings._resolve_path(paths_cfg["media_dir"])
                if "output_dir" in paths_cfg:
                    settings.output_dir = settings._resolve_path(paths_cfg["output_dir"])
                if "log_dir" in paths_cfg:
                    settings.log_dir = settings._resolve_path(paths_cfg["log_dir"])
                if "prompts_dir" in paths_cfg:
                    settings.prompts_dir = settings._resolve_path(paths_cfg["prompts_dir"])
                if "config_dir" in paths_cfg:
                    settings.config_dir = settings._resolve_path(paths_cfg["config_dir"])

            except Exception as e:
                raise ConfigurationError(f"Failed to parse config file at {config_file}: {str(e)}")

        return settings


_settings_instance: Optional[Settings] = None


def get_settings(config_path: Optional[str] = None) -> Settings:
    """Get singleton Settings instance."""
    global _settings_instance
    if _settings_instance is None or config_path is not None:
        _settings_instance = Settings.load_from_yaml(config_path)
    return _settings_instance
