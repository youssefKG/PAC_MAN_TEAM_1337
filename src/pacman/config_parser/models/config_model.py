from pydantic import Field

from .base_model import AppBaseModel
from .maze_model import MazeConfig
from .player_model import PlayerConfig
from .score_model import ScoreConfig


class Config(AppBaseModel):
    highscore_filename: str = Field(
        default="high_scores.json", pattern=r"^[^/\\\x00]+\.json$"
    )
    player: PlayerConfig = Field(default_factory=PlayerConfig)
    maze: MazeConfig = Field(default_factory=MazeConfig)
    score: ScoreConfig = Field(default_factory=ScoreConfig)
