from pydantic import Field

from .base_model import AppBaseModel


class LevelConfig(AppBaseModel):
    total_cols: int = Field(default=28, ge=6, le=120)
    total_rows: int = Field(default=31, ge=6, le=120)
    level_max_time: int = Field(default=90, ge=1)
