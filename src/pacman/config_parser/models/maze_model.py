import logging

from pydantic import Field, field_validator

from .base_model import AppBaseModel
from .level_model import LevelConfig


MIN_LEVELS = 10
logger = logging.getLogger(__name__)


class MazeConfig(AppBaseModel):
    """Keep configured levels and fill missing slots with safe defaults."""

    seed: int = Field(default=42, ge=1)
    levels: list[LevelConfig] = Field(
        default_factory=lambda: [LevelConfig() for _ in range(MIN_LEVELS)],
        min_length=MIN_LEVELS,
    )

    @field_validator("levels", mode="before")
    @classmethod
    def complete_levels(cls, value: object) -> object:
        """Pad short lists before validation without changing the input."""
        if not isinstance(value, list) or len(value) >= MIN_LEVELS:
            return value

        missing = MIN_LEVELS - len(value)
        logger.warning(
            "maze.levels requires at least %d levels. Adding %d defaults.",
            MIN_LEVELS, missing,
        )
        return value + [LevelConfig() for _ in range(missing)]
