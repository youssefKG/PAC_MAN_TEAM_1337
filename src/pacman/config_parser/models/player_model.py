import logging
from typing import Any

from pydantic import Field, model_validator
from pydantic.fields import FieldInfo

from .base_model import AppBaseModel


logger = logging.getLogger(__name__)


class PlayerConfig(AppBaseModel):
    lives: int = Field(default=3, ge=1, le=10)
    speed: int = Field(default=5, ge=1, le=120)
    start_position: list[int] = Field(
        default_factory=lambda: [1, 1], min_length=2, max_length=2
    )

    @model_validator(mode="before")
    @classmethod
    def validate_player_config(cls, raw_player_data: Any) -> Any:
        if not isinstance(raw_player_data, dict):
            cls.__log_invalid_object(raw_player_data)
            return {}

        return cls.__validate_player_fields(dict(raw_player_data))

    @classmethod
    def __validate_player_fields(
        cls, sanitized_player_data: dict[str, Any]
    ) -> dict[str, Any]:
        for field_name, field_definition in cls.model_fields.items():
            if field_name not in sanitized_player_data:
                continue

            sanitized_player_data[field_name] = cls.__validate_player_field(
                field_name,
                field_definition,
                sanitized_player_data[field_name],
            )
        return sanitized_player_data

    @classmethod
    def __validate_player_field(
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
        elif field_definition.annotation == list[int]:
            rejection_reason = cls.__get_position_rejection_reason(
                provided_value, field_definition
            )

        if rejection_reason is None:
            return provided_value

        logger.warning(
            "PlayerConfig.%s: Invalid value %r. %s.",
            field_name,
            cls.__safe_log_value(provided_value),
            rejection_reason,
        )
        return field_definition.get_default(call_default_factory=True)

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
    def __get_position_rejection_reason(
        cls, provided_value: Any, field_definition: FieldInfo
    ) -> str | None:
        if not isinstance(provided_value, list):
            return "Expected a list of integers"
        if any(type(position) is not int for position in provided_value):
            return "Expected a list of integers"

        for constraint in field_definition.metadata:
            minimum_length = getattr(constraint, "min_length", None)
            maximum_length = getattr(constraint, "max_length", None)
            if (
                minimum_length is not None
                and len(provided_value) < minimum_length
            ):
                return f"Must contain at least {minimum_length} items"
            if (
                maximum_length is not None
                and len(provided_value) > maximum_length
            ):
                return f"Must contain at most {maximum_length} items"
        return None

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
