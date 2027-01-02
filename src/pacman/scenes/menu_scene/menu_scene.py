from typing import override
from src.core import ImageType, Engine, Container
from src.core import Key
from .menu import Menu, MenuButtonType
from src.pacman.scenes.base import BaseScene
from src.pacman.game_state import GameStateManager, GameState


class MenuScene(BaseScene):
    def __init__(
        self, engine: Engine, game_state_manager: GameStateManager
    ) -> None:
        super().__init__(engine)
        self.__window_width: int
        self.__window_height: int
        self.__window_width, self.__window_height = (
            self._engine.window_dimension
        )
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__container: Container
        self.__menu: Menu
        self.__set_events_to_events_container()

    def __set_events_to_events_container(self) -> None:
        self._events_container.add_event(
            key=Key.UP, callback=lambda: self.__menu.on_change(Key.UP)
        )
        self._events_container.add_event(
            key=Key.DOWN, callback=lambda: self.__menu.on_change(Key.DOWN)
        )
        self._events_container.add_event(
            key=Key.ENTER, callback=self.__change_scene
        )

    @override
    def mount(self) -> None:
        self.__container = (
            self._engine.new_image(
                image_type=ImageType.CONTAINER,
                width=self.__window_width,
                height=self.__window_height,
                position=(0, 0),
            )
            .set_parent()
            .create()
        )
        self.__menu = Menu(
            parent=self.__container,
            engine=self._engine,
            event_container=self._events_container,
        )
        self.__container.mount()
        self.__menu.mount()
        super().mount()

    @override
    def unmount(self) -> None:
        super().unmount()
        self.__container.delete()
        self.__menu.delete()

    def __change_scene(self) -> None:
        match self.__menu.active_button:
            case MenuButtonType.PLAY:
                self.__game_state_manager.change_state(GameState.PLAY)
            case MenuButtonType.QUIT:
                self.__game_state_manager.change_state(GameState.QUIT)
            case MenuButtonType.HIGH_SCORES:
                self.__game_state_manager.change_state(GameState.HIGH_SCORES)
            case MenuButtonType.INSTRUCTIONS:
                self.__game_state_manager.change_state(GameState.INSTRUCTIONS)
        self.unmount()

    @override
    def update(self) -> None:
        pass

    @override
    def render(self) -> None:
        pass

    def delete(self) -> None:
        self.__container.delete()
