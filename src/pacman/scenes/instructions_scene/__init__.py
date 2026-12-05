from typing import override 
import random

from src.core import Engine, PixelImage, ImageType, Key

from src.pacman.game_state import GameStateManager, GameState
from src.pacman.scenes.base import BaseScene
from src.pacman.scenes.common import Direction, Pacman, Pacgum
from src.mazegenerator import MazeGenerator

from .guide import Guide
from .instructions_state import TutorialStep, InstructionsState, TutorialState
from .instructions_maze import InstructionsMaze

TOTAL_ROWS = 8
TOTAL_COLS = 8

class InstructionsScene(BaseScene):
    def __init__(
        self,
        engine: Engine,
        game_state_manager: GameStateManager
    ) -> None:
        random.seed(10)
        super().__init__(engine=engine)
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__scene_container: PixelImage = self.__new_scene_container()
        self.__maze_generator: MazeGenerator = MazeGenerator(size=(TOTAL_ROWS, TOTAL_COLS))
        self.__state: InstructionsState = InstructionsState()
        self.__maze_guide_wrapper: PixelImage = self.__new_maze_guide_wrapper()
        self.__instructions_maze: InstructionsMaze = InstructionsMaze(engine=self._engine, parent=self.__maze_guide_wrapper, maze_generator=self.__maze_generator)
        self.__pacgums: list[Pacgum | None] = self.__new_gums()
        self.__guide: Guide = Guide(
            engine=self._engine,
            parent=self.__maze_guide_wrapper,
            instructions_state=self.__state
        )
        # ************************ START LIVING ENTITIES *************************
        self.__pacman: Pacman = self.__new_pacman()
        self.__pacman.update(1)
        # ************************ END LIVING ENTITIES *************************

    @override
    def update(self, elapsed_time: float) -> None:
        self.__guide.update(elapsed_time)
        if self.__state.tutorial_state == TutorialState.ACTIVE:
            match self.__state.tutorial_step:
                case TutorialStep.MOVEMENT:
                    if len(self.__state.pressed_keys) == 8:
                        self.__state.tutorial_step = TutorialStep.COLLECT_GUM
                        [gum.display() for gum in self.__pacgums if gum]
                        self.__state.tutorial_state = TutorialState.INACTIVE
                case TutorialStep.COLLECT_GUM:
                    if self.__state.eaten_gums_counter >= 4:
                        self.__state.tutorial_step = TutorialStep.GHOST_ACTIVATION
                        self.__state.tutorial_state = TutorialState.INACTIVE
                    self.__check_pacman_collision_with_pacgums()
                case _:
                    pass
                # case TutorialStep.COLLECT_GUM:
                #     if self.__state.eaten_gums_counter >= 4:
                #         self.__state.tutorial_step = TutorialStep.GHOST_ACTIVATION
                #         self.__state.tutorial_state = TutorialState.INACTIVE
                #     self.__check_pacman_collision_with_pacgums()
                # case TutorialStep.GHOST_ACTIVATION:
                #     if self.__state.eaten_gums_counter == self.__state.total_gums:
                #         self.__state.tutorial_step = TutorialStep.VICTORY
                #         self.__state.tutorial_state = TutorialState.INACTIVE
                #     if self.__state.pacman_step == 5:
                #         self.__state.tutorial_step = TutorialStep.COLLECT_SUPER_GUM
                #         self.__state.tutorial_state = TutorialState.INACTIVE
                #     self.__check_pacman_collision_with_pacgums()
                # case TutorialStep.COLLECT_SUPER_GUM:
                #     self.__tutorial_state = TutorialState.ACTIVE
                #     self.__check_pacman_collision_with_pacgums()
                # case TutorialStep.DEFEAT:
                #     pass
                # case TutorialStep.VICTORY:
                #     pass
            self.__pacman.update(elapsed_time)

    @override
    def mount(self) -> None:
        super().mount()
        if not self.__state.is_maze_generated:
            self.__state.is_maze_generated = True
            self.__maze_generator.generate()
            self.__instructions_maze.draw()
            self.__add_pacman_events()
            self.__add_scene_events()
        self.__scene_container.mount()

    @override
    def unmount(self) -> None:
        super().unmount()
        self.__scene_container.unmount()

    def __check_pacman_collision_with_pacgums(self) -> None:
        pacman_x, pacman_y = self.__pacman.position_on_maze()
        pacman_col, pacman_row = self.__instructions_maze.maze.x_y_to_col_row(pacman_y, pacman_x)
        if (pacman_col , pacman_row) not in self.__state.eaten_gums_row_col:
            pacgum_idx: int = pacman_row * self.__instructions_maze.total_rows + pacman_col
            pacgum: Pacgum | None = self.__pacgums[pacgum_idx]
            if pacgum and self.__pacman.is_collide(pacgum):
                self.__state.eaten_gums_row_col.append((pacman_col, pacman_row))
                self.__state.eaten_gums_counter += 1
                pacgum.delete()

    def __get_position(self, row: int, col: int) -> tuple[int, int]:
        return (
            self.__instructions_maze[row][col].x + self.__instructions_maze.cell_border_size,
            self.__instructions_maze[row][col].y + self.__instructions_maze.cell_border_size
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

        match self.__state.tutorial_step:
            case TutorialStep.MOVEMENT if self.__state.tutorial_state == TutorialState.INACTIVE:
                self.__tutorial_state = TutorialState.ACTIVE
            case TutorialStep.COLLECT_GUM if self.__state.tutorial_state == TutorialState.INACTIVE:
                self.__state.tutorial_state = TutorialState.ACTIVE
            case TutorialStep.GHOST_ACTIVATION if self.__state.tutorial_state == TutorialState.INACTIVE:
                self.__state.tutorial_state = TutorialState.ACTIVE
            case TutorialStep.GHOST_ACTIVATION if self.__state.tutorial_state == TutorialState.ACTIVE:
                if self.__state.eaten_gums_counter == self.__state.total_gums:
                    self.__state.tutorial_step = TutorialStep.VICTORY
                    self.__state.tutorial_state = TutorialState.INACTIVE
                if self.__state.pacman_step == 5:
                    self.__state.tutorial_step = TutorialStep.COLLECT_SUPER_GUM
                    self.__state.tutorial_state = TutorialState.INACTIVE
            case TutorialStep.COLLECT_SUPER_GUM if self.__state.tutorial_state == TutorialState.INACTIVE:
                self.__tutorial_state = TutorialState.ACTIVE
            case TutorialStep.COLLECT_SUPER_GUM if self.__state.tutorial_state == TutorialState.ACTIVE:
                pass
            case TutorialStep.DEFEAT:
                pass
            case TutorialStep.VICTORY:
                pass
            case _:
                pass
        # if (
        #     self.__state.tutorial_state ==  TutorialState.INACTIVE
        #     and self.__state.tutorial_step == TutorialStep.MOVEMENT
        #     and len(self.__state.pressed_keys) == 0
        # ):
        #     self.__state.tutorial_state =  TutorialState.ACTIVE
        # if (
        #     len(self.__state.pressed_keys) == 4
        #     and self.__state.tutorial_step == TutorialStep.MOVEMENT
        # ):
        #     self.__state.tutorial_step = TutorialStep.COLLECT_GUM
        #     for gum in self.__pacgums:
        #         if gum:
        #             gum.display()
        #     self.__guide.update_dialogue()
    # **************************** END EVENTS ********************

    # ************** START SCENE INSTRUCTIONS COMPONENTS ********************
    def __new_gums(self) -> list[Pacgum | None]:
        pac_gums: list[Pacgum | None] = list()
        for row in range(TOTAL_ROWS):
            for col in range(TOTAL_COLS):
                gum: Pacgum | None = Pacgum(
                    engine=self._engine,
                    parent=self.__instructions_maze.maze_img,
                    position=self.__get_position(col, row),
                    size=int(self.__instructions_maze.cell_content_size),
                    maze=self.__instructions_maze.maze,
                    is_visible=False
                ) if (row, col) not in self.__instructions_maze.cells_42  else None
                pac_gums.append(gum)
        return pac_gums

    def __new_maze_guide_wrapper(self) -> PixelImage:
        return self._engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=.8,
            height=0.7,
            position=(.5, .5)
        ).set_parent(self.__scene_container).to_center().create()
        

    def __new_scene_container(self) -> PixelImage:
        window_width, window_height = self._engine.window_dimension
        return self._engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=window_width,
            height=window_height,
            position=(0, 0),
        ).set_parent().create()

    def __new_pacman(self) -> Pacman:
        return Pacman(
            engine=self._engine,
            parent=self.__instructions_maze.maze_img,
            position=self.__get_position(0, 0),
            size=int(self.__instructions_maze.cell_content_size),
            maze=self.__instructions_maze.maze
        )
    # ************** END SCENE INSTRUCTIONS COMPONENTS ********************

__all__ = ["InstructionsScene"]
