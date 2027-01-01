from pathlib import Path
from enum import Enum, auto
from src.pacman.validation_models import PlayerScoreModel, PlayerScoreRootModel
from pydantic import ValidationError
from src.utils import Logger
from src.pacman.config_parser import Config
from src.pacman.config_parser.models.level_model import LevelConfig


class GameState(Enum):
    MENU = auto()
    PLAY = auto()
    QUIT = auto()
    HIGH_SCORES = auto()
    INSTRUCTIONS = auto()


class GameStateManager:
    def __init__(
        self,
        *,
        default_state: GameState = GameState.MENU,
        config: Config
    ) -> None:
        self.__state: GameState = default_state
        self.__config: Config = config
        self.__lives: int
        self.__score: int
        self.reset_game()
        self.__players_scores: list[PlayerScoreModel] = self.__load_high_scores_players()


    @property
    def config(self) -> Config:
        return self.__config

    @property
    def state(self) -> GameState:
        return self.__state

    def change_state(self, new_state: GameState) -> None:
        self.__state = new_state

    @property
    def level_index(self) -> int:
        return self.__level_index

    @property
    def current_level(self) -> LevelConfig:
        return self.config.maze.levels[self.level_index]

    def advance_level(self) -> bool:
        if self.level_index + 1 >= len(self.config.maze.levels):
            return False
        self.__level_index += 1
        return True

    @property
    def lives(self) -> int:
        return self.__lives

    @property
    def score(self) -> int:
        return self.__score

    def lose_life(self) -> None:
        self.__lives = max(0, self.__lives - 1)

    def add_points(self, points: int) -> None:
        self.__score += points

    def reset_game(self) -> None:
        """Reset the current run while preserving configuration and high scores."""
        self.__level_index = 0
        self.__lives = self.config.player.lives
        self.__score = 0

    def __load_high_scores_players(self) -> list[PlayerScoreModel]:
        try:
            content = Path(self.config.highscore_filename).read_text(encoding="utf-8")
            scores = PlayerScoreRootModel.model_validate_json(content).root
            return sorted(scores, key=lambda score: score.points, reverse=True)[:10]
        except FileNotFoundError:
            return []
        except (OSError, UnicodeError, ValidationError) as error:
            Logger.error(str(error), "Game State Manager")
            return []

    def save_high_scores_players(self) -> None:
        try:
            with open(self.config.highscore_filename, "w", encoding="utf-8") as high_scores_file:
                players_scores: str = PlayerScoreRootModel(
                    self.__players_scores
                ).model_dump_json(indent=4)
                _ = high_scores_file.write(players_scores)
        except Exception as error:
            Logger.error(str(error), "Game State Manager")

    @property
    def players_score(self) -> list[PlayerScoreModel]:
        return self.__players_scores
