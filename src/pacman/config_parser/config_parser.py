import json
import logging
import sys
from pathlib import Path

from .models import Config

logger = logging.getLogger(__name__)


def validate_config(config_data: object) -> Config:
    return Config.model_validate(config_data, context={"from_file": True})


class ConfigParser:
    def __init__(self, config_file: str) -> None:
        self._path = Path(config_file)

    @staticmethod
    def display_usage() -> None:
        print("Usage: python3 pac-man.py <config.json>", file=sys.stderr)

    def parse(self) -> Config:
        try:
            with self._path.open(encoding="utf-8-sig") as source:
                # Preserve line numbers for JSON diagnostics.
                content = "".join(
                    "\n" if line.lstrip().startswith("#") else line
                    for line in source
                )
            data = json.loads(content)
        except (OSError, ValueError, RecursionError) as error:
            logger.warning("%s: %s. Using defaults.", self._path, error)
            return Config()
        return validate_config(data)
