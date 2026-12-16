import logging
from typing import Any

from pydantic import Field, model_validator
from pydantic.fields import FieldInfo

from .base_model import AppBaseModel
from .level_model import LevelConfig


logger = logging.getLogger(__name__)


class MazeConfig(AppBaseModel):
    levels: list[LevelConfig] = Field(
        default_factory=lambda: [LevelConfig()],
        min_length=1,
        max_length=10,
    )

    @model_validator(mode="before")
    @classmethod
    def validate_maze_config(cls, raw_maze_data: Any) -> Any:
        if not isinstance(raw_maze_data, dict):
            cls.__log_invalid_object(raw_maze_data)
            return {}

        return cls.__validate_maze_fields(dict(raw_maze_data))

    @classmethod
    def __validate_maze_fields(
        cls, sanitized_maze_data: dict[str, Any]
    ) -> dict[str, Any]:
        if "levels" not in sanitized_maze_data:
            return sanitized_maze_data

        field_definition = cls.model_fields["levels"]
        provided_levels = sanitized_maze_data["levels"]
        rejection_reason = cls.__get_levels_rejection_reason(
            provided_levels, field_definition
        )
        if rejection_reason is not None:
            logger.warning(
                "MazeConfig.levels: Invalid value %r. %s.",
                cls.__safe_log_value(provided_levels),
                rejection_reason,
            )
            sanitized_maze_data["levels"] = field_definition.get_default(
                call_default_factory=True
            )
            return sanitized_maze_data

        sanitized_maze_data["levels"] = cls.__validate_level_items(
            provided_levels
        )
        return sanitized_maze_data

    @classmethod
    def __get_levels_rejection_reason(
        cls, provided_levels: Any, field_definition: FieldInfo
    ) -> str | None:
        if not isinstance(provided_levels, list):
            return "Expected a list of levels"

        for constraint in field_definition.metadata:
            minimum_length = getattr(constraint, "min_length", None)
            maximum_length = getattr(constraint, "max_length", None)
            if (
                minimum_length is not None
                and len(provided_levels) < minimum_length
            ):
                return f"Must contain at least {minimum_length} levels"
            if (
                maximum_length is not None
                and len(provided_levels) > maximum_length
            ):
                return f"Must contain at most {maximum_length} levels"
        return None

    @classmethod
    def __validate_level_items(cls, provided_levels: list[Any]) -> list[Any]:
        sanitized_levels = list(provided_levels)
        for index, level_data in enumerate(sanitized_levels):
            if isinstance(level_data, (dict, LevelConfig)):
                continue

            logger.warning(
                "MazeConfig.levels[%d]: Invalid value %r. "
                "Expected a level object.",
                index,
                cls.__safe_log_value(level_data),
            )
            sanitized_levels[index] = LevelConfig()
        return sanitized_levels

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


LevelsConfig = MazeConfig
