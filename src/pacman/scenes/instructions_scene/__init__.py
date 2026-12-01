from typing import override 
from enum import Enum, auto

from src.core import Engine, PixelImage, ImageType, Key
from src.pacman.game_state import GameStateManager, GameState

from src.pacman.scenes.base import BaseScene
from .entities import Direction
from .pacman import Pacman
from .ghosts import Pinky
from .pacgum import Pacgum

from dataclasses import dataclass, field
from src.mazegenerator import MazeGenerator
from time import sleep

from .maze import Maze
from .guide import Guide

VERTICAL_CELLS = 8
HORIZONTAL_CELLS = 8
import random

class TutorialStep(Enum):
    MOVEMENT = auto()
    COLLECT_GUM = auto()
    COLLECT_SUPER_GUM = auto()
    GHOST_INTERACTION = auto()
    GHOST_ACTIVATION = auto()
    DEFEAT = auto()
    VICTORY = auto()


@dataclass(frozen=False)
class _InstructionsState:
    eaten_gums_counter: int = 0
    tutorial_step: TutorialStep = TutorialStep.MOVEMENT
    pressed_movement_key_counter: int = 0
    pressed_keys: list[tuple[Key, Key]] = field(default_factory=lambda: list())
    is_maze_generated: bool = False


class InstructionsScene(BaseScene):
    def __init__(
        self,
        engine: Engine,
        game_state_manager: GameStateManager
    ) -> None:
        random.seed(10)
        super().__init__(engine=engine)
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__window_width, self.__window_height = self._engine.window_dimension
        self.__scene_container: PixelImage = self.__new_scene_container()
        self.__maze_generator: MazeGenerator = MazeGenerator(size=(HORIZONTAL_CELLS, VERTICAL_CELLS))
        self.__maze_guide_wrapper: PixelImage = self.__new_maze_guide_wrapper()
        self.__guide: Guide = Guide(engine=self._engine, parent=self.__maze_guide_wrapper)
        self.__maze: Maze = self.__new_maze()
        self.__pacgums: list[Pacgum] = self.__new_gums()
        self.__state: _InstructionsState = _InstructionsState()

        # ************************ START LIVING ENTITIES *************************
        self.__pacman: Pacman = self.__new_pacman()
        self.__pinky: Pinky = self.__new_pinky()
        # ************************ END LIVING ENTITIES *************************

    @override
    def mount(self) -> None:
        super().mount()
        if not self.__state.is_maze_generated:
            self.__maze_generator.generate()
            self.__maze.draw()
            self.__state.is_maze_generated = True
            self.__add_pacman_events()
            self.__add_scene_events()
        self.__scene_container.mount()

    @override
    def unmount(self) -> None:
        super().unmount()
        self.__scene_container.unmount()

    @override
    def update(self, elapsed_time: float) -> None:
        self.__guide.update(elapsed_time)
        if self.__state.tutorial_step not in (TutorialStep.DEFEAT, TutorialStep.VICTORY):
            self.__pinky.update(elapsed_time)
            self.__pacman.update(elapsed_time)
            self.__check_pacman_collision_with_pacgums(elapsed_time)
        else:
            if self.__state.tutorial_step == TutorialStep.VICTORY:
                pass
            elif self.__state.tutorial_step == TutorialStep.DEFEAT:
                pass

    def __check_pacman_collision_with_pacgums(self, elapsed_time: float) -> None:
        for idx, gum in enumerate(self.__pacgums.copy()):
            if self.__pacman.is_collide(gum):
                gum.delete()
                del self.__pacgums[idx]

            else:
                gum.update(elapsed_time)

    def __get_position(self, row: int, col: int) -> tuple[int, int]:
        return (
            row * self.__maze.cell_size + self.__maze.cell_border_size,
            col * self.__maze.cell_size + self.__maze.cell_border_size
        )

    # **************************** START EVENTS ********************
    def __add_pacman_events(self) -> None:
        self._events_container.add_event(key=Key.W, callback=lambda: self.__change_pacman_direction(Key.UP))
        self._events_container.add_event(key=Key.UP, callback=lambda: self.__change_pacman_direction(Key.W))

        self._events_container.add_event(key=Key.DOWN, callback=lambda: self.__change_pacman_direction(Key.DOWN))
        self._events_container.add_event(key=Key.S, callback=lambda: self.__change_pacman_direction(Key.S))

        self._events_container.add_event(key=Key.LEFT, callback=lambda: self.__change_pacman_direction(Key.LEFT))
        self._events_container.add_event(key=Key.A, callback=lambda: self.__change_pacman_direction(Key.A))

        self._events_container.add_event(key=Key.RIGHT, callback=lambda: self.__change_pacman_direction(Key.RIGHT))
        self._events_container.add_event(key=Key.D, callback=lambda: self.__change_pacman_direction(Key.D))


    def __add_scene_events(self) -> None:
        def on_escape() -> None:
            self.unmount()
            self.__game_state_manager.change_state(GameState.MENU)

        self._events_container.add_event(key=Key.J, callback=lambda: self.__guide.update_text("HELLO WORLD"))
        self._events_container.add_event(key=Key.ESC, callback=on_escape)


    def __change_pacman_direction(self, pressed_key: Key) -> None:
        match pressed_key:
            case Key.UP | Key.W :
                self.__pacman.change_direction(Direction.UP)
                if (Key.UP, Key.W) not in self.__state.pressed_keys:
                    self.__state.pressed_keys.append((Key.UP, Key.W))
            case Key.DOWN | Key.S:
                self.__pacman.change_direction(Direction.DOWN)
                if (Key.DOWN, Key.S) not in self.__state.pressed_keys:
                    self.__state.pressed_keys.append((Key.DOWN, Key.S))
            case Key.LEFT | Key.A:
                self.__pacman.change_direction(Direction.LEFT)
                if (Key.LEFT, Key.A) not in self.__state.pressed_keys:
                    self.__state.pressed_keys.append((Key.LEFT, Key.A))
            case Key.RIGHT | Key.D:
                self.__pacman.change_direction(Direction.RIGHT)
                if (Key.RIGHT, Key.D) not in self.__state.pressed_keys:
                    self.__state.pressed_keys.append((Key.RIGHT, Key.D))
            case _:
                ...
        if (
            len(self.__state.pressed_keys) == 4
            and self.__state.tutorial_step == TutorialStep.MOVEMENT
        ):
            self.__guide.update_text("Congratulation")
            self.__tutorial_step = TutorialStep.COLLECT_GUM
    # **************************** END EVENTS ********************

    # ************** START SCENE INSTRUCTIONS COMPONENTS ********************
    def __new_gums(self) -> list[Pacgum]:
        return [
            self.__new_super_pacgum(col, row)
            for col in range(VERTICAL_CELLS)
            for row in range(HORIZONTAL_CELLS) if (col, row) not in self.__maze.cells_42 and (row, col) != (0, 0)
        ]

    def __new_maze(self) -> Maze:
        return Maze(
            engine=self._engine,
            maze_generator=self.__maze_generator,
            parent=self.__maze_guide_wrapper,
            vertical_cells=VERTICAL_CELLS,
            horizontal_cells=HORIZONTAL_CELLS,
        )

    def __new_maze_guide_wrapper(self) -> PixelImage:
        return self._engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=.8,
            height=0.7,
            position=(.5, .5)
        ).set_parent(self.__scene_container).to_center().create()
        

    def __new_scene_container(self) -> PixelImage:
        return self._engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=self.__window_width,
            height=self.__window_height,
            position=(0, 0),
        ).set_parent().create()

    def __new_pacman(self) -> Pacman:
        return Pacman(
            engine=self._engine,
            parent=self.__maze.maze,
            position=self.__get_position(0, 0),
            size=int(self.__maze.cell_content_size),
            maze=self.__maze
        )
    
    def __new_pinky(self) -> Pinky:
        return Pinky(
            engine=self._engine,
            parent=self.__maze.maze,
            position=self.__get_position(4, 4),
            size=self.__maze.cell_content_size,
            maze=self.__maze
        )

    def __new_super_pacgum(self, row: int, col: int) -> Pacgum:
        return Pacgum(
            engine=self._engine,
            parent=self.__maze.maze,
            position=self.__get_position(col, row),
            size=int(self.__maze.cell_content_size),
            maze=self.__maze
        )
    # ************** END SCENE INSTRUCTIONS COMPONENTS ********************

__all__ = ["InstructionsScene"]
