from pydantic import Field

from .base_model import AppBaseModel


class PlayerConfig(AppBaseModel):
    lives: int = Field(default=3, ge=1, le=10)
