import sys
from src.pacman.game_state import GameStateManager, GameState
from src.core import (
    Engine,
    engine,
)
from src.pacman.scenes import SceneManager
from src.pacman.config_parser import ConfigParser, Config


class Pacman:
    def __init__(self) -> None:
        if len(sys.argv) != 2:
            ConfigParser.display_usage()
            sys.exit(1)

        config_parser: ConfigParser = ConfigParser(sys.argv[1])
        config: Config = config_parser.parse()

        self.__engine: Engine = engine(
           title="PACMAN",
           # window_height=1020,
           # window_width=2020,
           monitor_size=True,
        )
        self.__game_state_manager: GameStateManager = GameStateManager()
        self.__scene_manager: SceneManager = SceneManager(
            engine=self.__engine,
            game_state_manager=self.__game_state_manager,
            config=config
        )


    def run(self) -> None:
        self.__engine.game_loop(update=self.__scene_manager.update, render=self.__scene_manager.render)

__all__ = ["Pacman"]
