from pydantic import Field

from .base_model import AppBaseModel
from .level_model import LevelConfig


class MazeConfig(AppBaseModel):
    seed: int = Field(default=42, ge=1)
    levels: list[LevelConfig] = Field(
        default_factory=lambda: [LevelConfig() for _ in range(10)],
        min_length=1,
    )
