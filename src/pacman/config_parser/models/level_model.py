import logging
from typing import Any

from pydantic import Field, model_validator
from pydantic.fields import FieldInfo

from .base_model import AppBaseModel


logger = logging.getLogger(__name__)


class Level(AppBaseModel):
    total_cols: int = Field(default=28, ge=20, le=120)
    total_rows: int = Field(default=31, ge=20, le=120)
    pacgum_count: int = Field(default=240, ge=0, le=500)
    super_pacgum_int: int = Field(default=4, ge=0, le=500)

    @model_validator(mode="before")
    @classmethod
    def validate_level(cls, raw_level_data: Any) -> Any:
        if not isinstance(raw_level_data, dict):
            cls.__log_invalid_object(raw_level_data)
            return {}

        return cls.__validate_level_fields(dict(raw_level_data))

    @classmethod
    def __validate_level_fields(
        cls, sanitized_level_data: dict[str, Any]
    ) -> dict[str, Any]:
        for field_name, field_definition in cls.model_fields.items():
            if field_name not in sanitized_level_data:
                continue

            provided_value = sanitized_level_data[field_name]
            rejection_reason = cls.__get_integer_rejection_reason(
                provided_value, field_definition
            )
            if rejection_reason is None:
                continue

            logger.warning(
                "Level.%s: Invalid value %r. %s.",
                field_name,
                cls.__safe_log_value(provided_value),
                rejection_reason,
            )
            sanitized_level_data[field_name] = field_definition.get_default(
                call_default_factory=True
            )
        return sanitized_level_data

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


LevelConfig = Level
