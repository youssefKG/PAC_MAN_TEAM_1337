from typing import override 
from src.core import Engine, PixelImage, ImageType, Key
from src.pacman.game_state import GameStateManager, GameState
from src.pacman.scenes.base import BaseScene
from src.pacman.scenes.common import Direction, Pacman, Pacgum, MazeBoard, MazeBoardState, Pinky, PacgumFactory, SuperPacgum, PacgumType, Blinky
from src.mazegenerator import MazeGenerator

from .guide import Guide
from .instructions_state import TutorialStep, InstructionsState, TutorialState
from .instructions_maze import InstructionsMaze, TOTAL_ROWS, TOTAL_COLS
from .victory_component import VictoryComponent
from .timer import Timer
import random
from enum import Enum, auto

#NOTE: is only for testing the maze board change state remove it later
# from collections.abc import Generator
#TODO: need to put pacman on the center of maze and super pacgum and ghosts in corridorres of maze
#TODO: make function for respawn pacman on the maze


CAPSULE_TIME: float = 100
FRAME_PASSED = 0
SPEED = 2
TOTAL_SUPER_PACGUM = 4
PACMAN_START_COL = (TOTAL_COLS - 1) // 2
PACMAN_START_ROW = (TOTAL_ROWS - 1) // 2

class DevlopementMode(Enum):
    DEV = auto()
    PRO = auto()

DEVLOPEMENT_MODE = DevlopementMode.PRO


class InstructionsScene(BaseScene):
    def __init__(
        self,
        engine: Engine,
        game_state_manager: GameStateManager
    ) -> None:
        super().__init__(engine=engine)
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__scene_container: PixelImage = self.__new_scene_container()
        self.__maze_generator: MazeGenerator = MazeGenerator(size=(TOTAL_COLS, TOTAL_ROWS))
        self.__state: InstructionsState = InstructionsState()
        self.__instructions_maze: InstructionsMaze = InstructionsMaze(
            engine=self._engine,

            parent=self.__scene_container,
            maze_generator=self.__maze_generator
        )
        self.__guide: Guide = Guide(
            engine=self._engine,
            parent=self.__instructions_maze.maze_background,
            instructions_state=self.__state
        )
        # ******************* PACGUMS(SUPER, REGULAR) START *****************
        self.__pacgum_factory: PacgumFactory = PacgumFactory(
                engine=self._engine,
                parent=self.__instructions_maze.maze_img,
        )
        self.__super_pacgums: list[SuperPacgum] = self.__new_super_pacgums()
        self.__pacgums: list[Pacgum | None] = self.__new_pacgums()
        # ******************* PACGUMS(SUPER, REGULAR) START *****************

        # ************************ START LIVING ENTITIES *************************
        self.__pacman: Pacman = self.__new_pacman()
        self.__pinky: Pinky = self.__new_pinky()
        self.__blinky: Blinky = self.__new_blinky()
        # ************************ END LIVING ENTITIES *************************
        self.__maze_board: MazeBoard = self.__new_maze_board()
        self.__timer: Timer = Timer(engine=engine, parent=self.__instructions_maze.maze_img)
        # self.__victory_component: VictoryComponent = VictoryComponent(
        #     engine=self._engine,
        #     parent=self.__instructions_maze.maze_img
        # )

    @override
    def update(self) -> None:
        if self.__state.tutorial_state == TutorialState.ACTIVE:
            match self.__state.tutorial_step:
                case TutorialStep.MOVEMENT:
                    if len(self.__state.pressed_keys) == 4:
                        self.__state.tutorial_step = TutorialStep.PACGUM
                        self.__show_pacgums()
                        self.__state.tutorial_state = TutorialState.INACTIVE
                        self.__guide.mount()
                        self.__maze_board.pause_time()
                    else:
                        self.__pacman.update()
                case TutorialStep.PACGUM:
                    if self.__state.eaten_gums_counter >= 5:
                        self.__state.tutorial_step = TutorialStep.GHOST_CHASE
                    else:
                        self.__check_pacman_collision_with_pacgums()
                        self.__pacman.update()
                case TutorialStep.GHOST_CHASE:
                    self.__show_super_pacgums()
                    self.__guide.mount()
                    self.__state.tutorial_step = TutorialStep.SUPER_PACGUM
                    self.__state.tutorial_state = TutorialState.INACTIVE
                case TutorialStep.SUPER_PACGUM:
                    self.__guide.mount()
                    self.__state.tutorial_step = TutorialStep.GAME_PLAY
                    self.__state.tutorial_state = TutorialState.INACTIVE
                case TutorialStep.GHOST_EATEN:
                    self.__guide.mount()
                    self.__state.tutorial_step = TutorialStep.GHOST_EATEN
                    self.__state.tutorial_state = TutorialState.INACTIVE
                case TutorialStep.EAT_SUPER_PACGUM:
                    self.__guide.mount()
                    self.__state.tutorial_step = TutorialStep.GAME_PLAY
                    self.__state.tutorial_state = TutorialState.INACTIVE
                case TutorialStep.PLAYER_RESPAWN:
                    if not self.__state.is_game_play_activated:
                        self.__guide.mount()
                        self.__state.tutorial_state = TutorialState.INACTIVE
                        self.__state.is_game_play_activated = True
                    else:
                        self.__timer.mount()
                        self.__state.tutorial_step  = TutorialStep.RESPAWN_TIME_CLOCK
                case TutorialStep.RESPAWN_TIME_CLOCK:
                    if self.__state.respawn_time_counter + self._engine.delta_time <= self.__state.time_to_respawn:
                        self.__state.respawn_time_counter += self._engine.delta_time
                    else:
                        self.__state.respawn_time_counter = .0
                        x, y = self.__col_row_to_x_y_on_maze(PACMAN_START_COL, PACMAN_START_ROW)
                        self.__pacman.set_position(x, y)
                        self.__timer.unmount()
                        self.__state.tutorial_step = TutorialStep.GAME_PLAY
                case TutorialStep.GAME_PLAY:
                    self.__check_pacman_collision_with_pacgums()
                    self.__check_collistion_with_super_pacgum()
                    self.__check_collision_with_ghost()
                    self.__pacman.update()
                case TutorialStep.DEFEAT:
                    pass
                case TutorialStep.VICTORY:
                    pass
        # self.__blinky.update()

    @override
    def render(self) -> None:
        if self.__state.tutorial_state  == TutorialState.ACTIVE:
            self.__guide.render()
        else:
            match self.__state.tutorial_step:
                case TutorialStep.DEFEAT | TutorialStep.VICTORY:
                    pass
                case TutorialStep.MOVEMENT | TutorialStep.PACGUM | TutorialStep.GAME_PLAY:
                    self.__pacman.render()
                    self.__maze_board.render()
                    if TutorialStep.GAME_PLAY:
                        self.__blinky.render()
                case TutorialStep.RESPAWN_TIME_CLOCK:
                    pass
                case _:
                    pass
        if self.__state.tutorial_state == TutorialState.ACTIVE:
            self.__pacman.render()
        else:
            self.__guide.render()
        if self.__state.tutorial_step not in (TutorialStep.VICTORY, TutorialStep.DEFEAT):
            self.__maze_board.render()
        for super_pacgum in self.__super_pacgums:
            super_pacgum.render()
        self.__timer.render()
        # self.__victory_component.render()

    def __check_pacman_collision_with_pacgums(self) -> None:
        pacman_x, pacman_y = self.__pacman.position_on_maze()
        pacman_col, pacman_row = self.__instructions_maze.maze.x_y_to_col_row(x=pacman_x, y=pacman_y)
        pacgum_idx: int = pacman_row * self.__instructions_maze.total_rows + pacman_col
        pacgum: Pacgum | None = self.__pacgums[pacgum_idx]
        if pacgum is not None and self.__pacman.is_collide(pacgum):
            self.__state.eaten_gums_counter += 1
            self.__state.score += self.__state.score_per_pacgum
            self.__maze_board.update_score(self.__state.score)
            pacgum.delete()
            self.__pacgums[pacgum_idx] = None


    # ********************************** UPDATE END ***********************************

    @override
    def mount(self) -> None:
        super().mount()
        if not self.__state.is_maze_generated:
            self.__state.is_maze_generated = True
            self.__maze_generator.generate()
            self.__instructions_maze.draw()
            self.__add_scene_events()
        self.__scene_container.mount()

    @override
    def unmount(self) -> None:
        super().unmount()
        self.__scene_container.unmount()


    def __show_pacgums(self) -> None:
        # self.__super_pacgums: list[SuperPacgum | None] = 
        for pacgum in self.__pacgums:
            if pacgum:
                pacgum.display()

    # **************************** START EVENTS ********************
    def __resume_game(self) -> None:
        if self.__state.tutorial_state == TutorialState.INACTIVE:
            self.__state.tutorial_state= TutorialState.ACTIVE
            self.__guide.unmount()

    def __change_pacman_direction(self, pressed_key: Key) -> None:
        if self.__state.tutorial_state == TutorialState.ACTIVE:
            match pressed_key:
                case Key.UP | Key.W:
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

    def __add_scene_events(self) -> None:
        def on_escape() -> None:
            self.unmount()
            self.__game_state_manager.change_state(GameState.MENU)
        self._events_container.add_event(key=Key.W, callback=lambda: self.__change_pacman_direction(Key.W))
        self._events_container.add_event(key=Key.UP, callback=lambda: self.__change_pacman_direction(Key.UP))
        self._events_container.add_event(key=Key.DOWN, callback=lambda: self.__change_pacman_direction(Key.DOWN))
        self._events_container.add_event(key=Key.S, callback=lambda: self.__change_pacman_direction(Key.S))
        self._events_container.add_event(key=Key.LEFT, callback=lambda: self.__change_pacman_direction(Key.LEFT))
        self._events_container.add_event(key=Key.D, callback=lambda: self.__change_pacman_direction(Key.D))
        self._events_container.add_event(key=Key.RIGHT, callback=lambda: self.__change_pacman_direction(Key.RIGHT))
        self._events_container.add_event(key=Key.A, callback=lambda: self.__change_pacman_direction(Key.A))
        self._events_container.add_event(key=Key.ESC, callback=on_escape)
        self._events_container.add_event(key=Key.ENTER, callback=self.__resume_game)
        # self._events_container.add_event(key=Key.L, callback=self.__reset)
    # **************************** END EVENTS ********************

    # ************** START SCENE INSTRUCTIONS COMPONENTS ********************
    def __new_pacgums(self) -> list[Pacgum | None]:
        pacgums: list[Pacgum | None] = list()
        for row in range(TOTAL_ROWS):
            for col in range(TOTAL_COLS):
                if (
                    (col, row) not in self.__instructions_maze.cells_42
                    and (col, row) not in self.__state.super_pacgums_col_row
                ):
                    gum: Pacgum = self.__pacgum_factory.create(
                        pacgum_type=PacgumType.REGULAR,
                        position=self.__col_row_to_x_y_on_maze(col, row),
                        size=self.__instructions_maze.cell_content_size,
                        is_visible=False
                    )
                    pacgums.append(gum)
                else:
                    pacgums.append(None)
        return pacgums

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
            position=self.__col_row_to_x_y_on_maze(
                (self.__instructions_maze.total_cols - 1) // 2,
                (self.__instructions_maze.total_rows - 1) // 2
            ),
            size=int(self.__instructions_maze.cell_content_size),
            maze=self.__instructions_maze.maze
        )

    def __new_pinky(self) -> Pinky:
        return Pinky(
            engine=self._engine,
            parent=self.__instructions_maze.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                self.__instructions_maze.maze.total_cols - 1,
                self.__instructions_maze.total_rows - 1
            ),
            size=int(self.__instructions_maze.cell_content_size),
            maze=self.__instructions_maze.maze,
            pacman_position=self.__pacman.position()
        )

    def __new_blinky(self) -> Blinky:
        return Blinky(
            engine=self._engine,
            parent=self.__instructions_maze.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                self.__instructions_maze.maze.total_cols - 1,
                self.__instructions_maze.total_rows - 1
            ),
            size=int(self.__instructions_maze.cell_content_size),
            maze=self.__instructions_maze.maze,
            pacman_position=self.__pacman.position()
        )
    def __new_maze_board(self) -> MazeBoard:
        maze_board: MazeBoard = MazeBoard(
            engine=self._engine,
            maze=self.__instructions_maze.maze,
            state=MazeBoardState(
                total_time=self.__state.total_time,
                total_score=(
                    self.__state.score_per_pacgum * sum(1 for pacgum in self.__pacgums if pacgum)
                    + self.__state.score_per_super_pacgum  * self.__state.total_super_pacgums
                ),
                total_hearts=self.__state.total_hearts
            )
        )
        maze_board.pause_time()
        return maze_board

    def __new_super_pacgums(self) -> list[SuperPacgum]:
        super_pacgums: list[SuperPacgum] = list()
        available_cols_rows: list[tuple[int, int]] = list()
        for y in range(self.__instructions_maze.total_rows):
            for x in range(self.__instructions_maze.total_cols):
                if (x, y) not in self.__instructions_maze.cells_42:
                    available_cols_rows.append((x, y))
        for _ in range(self.__state.total_super_pacgums):
            x, y = random.choice(available_cols_rows)
            self.__state.super_pacgums_col_row.append((x, y))
            col, row = random.choice(available_cols_rows)
            col_row_idx: int = available_cols_rows.index((col, row))
            self.__state.super_pacgums_col_row.append((col, row))
            del available_cols_rows[col_row_idx]
            gum: SuperPacgum = self.__pacgum_factory.create(
                    size=self.__instructions_maze.cell_content_size,
                    position=self.__col_row_to_x_y_on_maze(col, row),
                    pacgum_type=PacgumType.SUPER,
                    is_visible=False
            )
            super_pacgums.append(gum)
        return super_pacgums

    def __show_super_pacgums(self) -> None:
        for super_pacgum in self.__super_pacgums:
            super_pacgum.display()

    def __check_collistion_with_super_pacgum(self) -> None:
        for idx, super_gum in enumerate(self.__super_pacgums.copy()):
            # TODO: make the ghost run away from pacman
            if self.__pacman.is_collide(super_gum):
                super_gum.delete()
                del self.__super_pacgums[idx]
                if not self.__state.is_super_pacgum_collected:
                    self.__state.is_super_pacgum_collected = True
                    self.__state.tutorial_step = TutorialStep.EAT_SUPER_PACGUM
    
    def __check_collision_with_ghost(self) -> None:
        if self.__pacman.is_collide(self.__pinky):
            if self.__state.consumed_hearts < self.__state.total_hearts:
                self.__state.tutorial_step = TutorialStep.PLAYER_RESPAWN
            else:
                self.__state.tutorial_step = TutorialStep.DEFEAT
            self.__maze_board.pop_heart()
    # ********************************* COLLISIONS START *******************************************

    # ************** END SCENE INSTRUCTIONS COMPONENTS ********************
    def __col_row_to_x_y_on_maze(self, col: int, row: int) -> tuple[int, int]:
        return (
            self.__instructions_maze[row][col].x + self.__instructions_maze.cell_border_size,
            self.__instructions_maze[row][col].y + self.__instructions_maze.cell_border_size
        )

    def __reset(self) -> None:
        for pacgum in self.__pacgums:
            if pacgum:
                pacgum.delete()
        for super_pacgum in self.__super_pacgums:
            super_pacgum.delete()
        new_pacman_x, new_pacman_y = self.__col_row_to_x_y_on_maze(0, 0)
        # self.__pacman.set_pacman_position(new_pacman_x, new_pacman_y)
        self.__state = InstructionsState()
        self.__maze_board.update_state(
            MazeBoardState(
                total_time=self.__state.total_time,
                total_score=(
                    self.__state.score_per_pacgum * sum(1 for pacgum in self.__pacgums if pacgum)
                    + self.__state.score_per_super_pacgum  * self.__state.total_super_pacgums
                ),
                total_hearts=self.__state.total_hearts
            )
        )
        self.__super_pacgums = self.__new_super_pacgums()
        self.__pacgums = self.__new_pacgums()
        for pacgum in self.__pacgums:
            if pacgum:
                pacgum.mount()
        for super_pacgum in self.__super_pacgums:
                super_pacgum.mount()
        # self.__guide.set_new_instructions_state(self.__state)
        self.__guide.mount()

__all__ = ["InstructionsScene"]
