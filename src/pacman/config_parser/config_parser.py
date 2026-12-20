import json
import logging
import os
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .json_parser import JSONParser, JSONValue
    from .models.config_model import Config
elif __package__:
    from .json_parser import JSONParser, JSONValue
    from .models.config_model import Config
else:
    from json_parser import JSONParser, JSONValue
    from models.config_model import Config


logger = logging.getLogger(__name__)


def validate_config(config_data: dict[str, JSONValue]) -> Config:
    """Validate an already parsed configuration dictionary."""
    return Config.model_validate(config_data)


class ConfigParser:
    def __init__(self, config_file: str) -> None:
        self.__config_file = config_file
        self.__json_parser = JSONParser()

        self.__is_exists()
        self.__is_a_file()
        self.__has_valid_extension()
        self.__is_readable()


    @staticmethod
    def display_usage() -> None:
        print(f"Usage: uv run python3 pacman.py <config.json>", file=sys.stderr)


    def __is_exists(self) -> None:
        if os.path.exists(self.__config_file):
            return
        raise FileNotFoundError(
            f"Configuration file does not exist: {self.__config_file}"
        )

    def __is_a_file(self) -> None:
        if os.path.isfile(self.__config_file):
            return
        raise FileNotFoundError(
            f"File not found: {self.__config_file}"
        )

    def __has_valid_extension(self) -> None:
        if self.__config_file.endswith(".json"):
            return

        raise ValueError(
            "Invalid configuration file: expected a .json extension, "
            f"got '{self.__config_file}'."
        )

    def __is_readable(self) -> None:
        if os.access(self.__config_file, os.R_OK):
            return
        raise PermissionError(
            f"Cannot read configuration file: {self.__config_file}"
        )

    def __read_config_file(self) -> str:
        with open(self.__config_file, encoding="UTF-8") as file:
            return file.read()

    def parse(self) -> Config:
        raw_content = self.__read_config_file()
        try:
            cleaned_content = self.__json_parser.parse(raw_content)
            config_json: dict[str, JSONValue] = (
                self.__json_parser.loads_config(cleaned_content)
            )
        except json.JSONDecodeError as error:
            logger.warning(
                "Config.<input>: Invalid JSON (%s). Using all defaults.",
                error.msg,
            )
            return Config()
        return Config.model_validate(config_json)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s:%(name)s:%(message)s",
        stream=sys.stderr,
        force=True,
    )
    _ = ConfigParser("config.json", JSONParser()).parse()
