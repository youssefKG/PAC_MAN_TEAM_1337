import logging
from typing import Any

from pydantic import (
    BaseModel, ConfigDict, ValidationError, ValidationInfo,
    ValidatorFunctionWrapHandler, field_validator, model_validator,
)
from pydantic_core import PydanticUseDefault

logger = logging.getLogger(__name__)


class AppBaseModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="ignore")

    @model_validator(mode="before")
    @classmethod
    def check_section(cls, data: Any, info: ValidationInfo) -> Any:
        if not isinstance(data, dict):
            logger.warning("%s expects an object. Using defaults.", cls.__name__)
            return {}
        if info.context and info.context.get("from_file"):
            missing = [key for key in cls.model_fields if key not in data]
            if missing:
                logger.warning("%s missing %s. Using defaults.",
                               cls.__name__, ", ".join(missing))
        return data

    @field_validator("*", mode="wrap")
    @classmethod
    def default_on_error(
        cls, value: Any, handler: ValidatorFunctionWrapHandler,
        info: ValidationInfo,
    ) -> Any:
        try:
            return handler(value)
        except ValidationError as error:
            logger.warning("%s.%s: %s. Using default.", cls.__name__,
                           info.field_name, error.errors()[0]["msg"])
            raise PydanticUseDefault() from error
