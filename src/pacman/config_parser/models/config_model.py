import logging
from typing import Any

from pydantic import Field, model_validator

from .base_model import AppBaseModel
from .game_model import GameConfig
from .ghost_model import GhostConfig
from .maze_model import MazeConfig
from .player_model import PlayerConfig
from .score_model import ScoreConfig


logger = logging.getLogger(__name__)


class Config(AppBaseModel):
    highscore_filename: str = "highscores.json"
    game: GameConfig = Field(default_factory=GameConfig)
    player: PlayerConfig = Field(default_factory=PlayerConfig)
    maze: MazeConfig = Field(default_factory=MazeConfig)
    score: ScoreConfig = Field(default_factory=ScoreConfig)
    ghost: GhostConfig = Field(default_factory=GhostConfig)

    @model_validator(mode="before")
    @classmethod
    def validate_config(cls, raw_config_data: Any) -> Any:
        if not isinstance(raw_config_data, dict):
            cls.__log_invalid_object(raw_config_data)
            return {}

        sanitized_config_data = dict(raw_config_data)
        sanitized_config_data = cls.__validate_nested_sections(
            sanitized_config_data
        )
        sanitized_config_data = cls.__validate_highscore_filename(
            sanitized_config_data
        )
        return sanitized_config_data

    @classmethod
    def __validate_nested_sections(
        cls, sanitized_config_data: dict[str, Any]
    ) -> dict[str, Any]:
        print(sanitized_config_data) 
        print("_" * 20)

        for field_name, field_definition in cls.model_fields.items():

            if field_name == "highscore_filename":
                continue
            if field_name not in sanitized_config_data:
                continue

            provided_value = sanitized_config_data[field_name]
            expected_model = field_definition.annotation
            if isinstance(provided_value, dict):
                continue
            if isinstance(expected_model, type) and isinstance(
                provided_value, expected_model
            ):
                continue

            logger.warning(
                "Config.%s: Invalid value %r. Expected an object.",
                field_name,
                cls.__safe_log_value(provided_value),
            )
            sanitized_config_data[field_name] = field_definition.get_default(
                call_default_factory=True
            )
        return sanitized_config_data

    @classmethod
    def __validate_highscore_filename(
        cls, sanitized_config_data: dict[str, Any]
    ) -> dict[str, Any]:
        field_name = "highscore_filename"
        if field_name not in sanitized_config_data:
            return sanitized_config_data

        provided_value = sanitized_config_data[field_name]
        if isinstance(provided_value, str):
            return sanitized_config_data

        field_definition = cls.model_fields[field_name]
        logger.warning(
            "Config.highscore_filename: Invalid value %r. Expected a string.",
            cls.__safe_log_value(provided_value),
        )
        sanitized_config_data[field_name] = field_definition.get_default(
            call_default_factory=True
        )
        return sanitized_config_data

    @classmethod
    def __log_invalid_object(cls, provided_value: Any) -> None:
        logger.warning(
            "%s.<model>: Invalid value %r. Expected an object.",
            cls.__name__,
            cls.__safe_log_value(provided_value),
        )

    @staticmethod
    def __safe_log_value(provided_value: Any) -> Any:
        if isinstance(provided_value, (dict, list)):
            return "<complex value>"
        return provided_value
