from src.pacman.game_state import GameState, GameStateManager
from src.core import Engine

# ************ SCENES START ***************************
from src.pacman.scenes.common import Background
from src.pacman.scenes.base import BaseScene
from src.pacman.scenes.high_scores_scene import HighScoresScene
from src.pacman.scenes.instructions_scene import InstructionsScene
from src.pacman.scenes.menu_scene import MenuScene
from src.pacman.scenes.game_scene import GameScene
# ************ SCENES END ***************************

# ************* Config *******************
from src.pacman.config_parser import Config
# ************* Config ******************


class SceneManager:
    def __init__(self, /, *, game_state_manager: GameStateManager, engine: Engine, config: Config) -> None:
        self.__engine: Engine = engine
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__background: Background = Background(self.__engine)
        self.__high_scores_scene: HighScoresScene = HighScoresScene(
            engine=self.__engine,
            game_state_manager=self.__game_state_manager
        )
        self.__menu_scene: MenuScene = MenuScene(
            self.__engine,
            self.__game_state_manager
        )
        self.__game_scene: GameScene = GameScene(
            self.__engine,
            self.__game_state_manager,
            config
        )
        self.__insructions_scene: InstructionsScene = InstructionsScene(
            engine=self.__engine,
            game_state_manager=self.__game_state_manager
        )
        self.__background.mount()

    def update(self) -> None:
        self.__background.update()
        match self.__game_state_manager.state:
            case GameState.MENU:
                self.__update_scene(self.__menu_scene)
            case GameState.HIGH_SCORES:
                self.__update_scene(self.__high_scores_scene)
            case GameState.INSTRUCTIONS:
                self.__update_scene(self.__insructions_scene)
            case GameState.PLAY:
                self.__update_scene(self.__game_scene)
                ...
            case _:
                ...

    def render(self) -> None:
        self.__background.render()
        match self.__game_state_manager.state:
            case GameState.MENU:
                self.__menu_scene.render()
            case GameState.HIGH_SCORES:
                self.__high_scores_scene.render()
            case GameState.INSTRUCTIONS:
                self.__insructions_scene.render()
            case GameState.QUIT:
                self.__engine.close_window()
            case GameState.PLAY:
                self.__game_scene.render()

    def __update_scene(self, scene: BaseScene) -> None:
        if not scene.is_visible:
            scene.mount()
        scene.update()
