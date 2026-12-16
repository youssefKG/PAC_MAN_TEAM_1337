from typing import ClassVar

from pydantic import BaseModel, ConfigDict


class AppBaseModel(BaseModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(
        strict=True,
        extra="ignore",
    )
