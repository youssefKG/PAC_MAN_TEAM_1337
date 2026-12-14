import logging
from typing import Any

from pydantic import Field, model_validator
from pydantic.fields import FieldInfo

from .base_model import AppBaseModel


logger = logging.getLogger(__name__)


class GameConfig(AppBaseModel):
    window_width: int = Field(default=1280, ge=800, le=1920)
    window_height: int = Field(default=720, ge=600, le=1280)
    window_title: str = "Pac-Man"
    frames_per_second: int = Field(default=60, ge=10, le=60)

    @model_validator(mode="before")
    @classmethod
    def validate_game_config(cls, raw_game_data: Any) -> Any:
        if not isinstance(raw_game_data, dict):
            cls.__log_invalid_object(raw_game_data)
            return {}

        return cls.__validate_game_fields(dict(raw_game_data))

    @classmethod
    def __validate_game_fields(
        cls, sanitized_game_data: dict[str, Any]
    ) -> dict[str, Any]:
        for field_name, field_definition in cls.model_fields.items():
            if field_name not in sanitized_game_data:
                continue

            sanitized_game_data[field_name] = cls.__validate_game_field(
                field_name,
                field_definition,
                sanitized_game_data[field_name],
            )
        return sanitized_game_data

    @classmethod
    def __validate_game_field(
        cls,
        field_name: str,
        field_definition: FieldInfo,
        provided_value: Any,
    ) -> Any:
        rejection_reason = None
        if field_definition.annotation is int:
            rejection_reason = cls.__get_integer_rejection_reason(
                provided_value, field_definition
            )
        elif field_definition.annotation is str:
            if not isinstance(provided_value, str):
                rejection_reason = "Expected a string"

        return cls.__use_default_for_invalid_value(
            field_name,
            field_definition,
            provided_value,
            rejection_reason,
        )

    @classmethod
    def __get_integer_rejection_reason(
        cls, provided_value: Any, field_definition: FieldInfo
    ) -> str | None:
        if type(provided_value) is not int:
            return "Expected an integer"

        for constraint in field_definition.metadata:
            minimum_inclusive = getattr(constraint, "ge", None)
            maximum_inclusive = getattr(constraint, "le", None)
            if (
                minimum_inclusive is not None
                and provided_value < minimum_inclusive
            ):
                return (
                    f"Must be greater than or equal to {minimum_inclusive}"
                )
            if (
                maximum_inclusive is not None
                and provided_value > maximum_inclusive
            ):
                return f"Must be less than or equal to {maximum_inclusive}"
        return None

    @classmethod
    def __use_default_for_invalid_value(
        cls,
        field_name: str,
        field_definition: FieldInfo,
        provided_value: Any,
        rejection_reason: str | None,
    ) -> Any:
        if rejection_reason is None:
            return provided_value

        logger.warning(
            "%s.%s: Invalid value %r. %s.",
            cls.__name__,
            field_name,
            cls.__safe_log_value(provided_value),
            rejection_reason,
        )
        return field_definition.get_default(call_default_factory=True)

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
