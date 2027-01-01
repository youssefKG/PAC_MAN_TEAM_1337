from pydantic import Field

from .base_model import AppBaseModel


class ScoreConfig(AppBaseModel):
    points_per_pacgum: int = Field(default=10, ge=1)
    points_per_super_pacgum: int = Field(default=50, ge=1)
    points_per_ghost: int = Field(default=200, ge=1)
