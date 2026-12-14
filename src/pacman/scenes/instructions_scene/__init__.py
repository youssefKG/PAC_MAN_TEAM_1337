from typing import override 

from src.core import Engine, PixelImage, ImageType, Key

from src.pacman.game_state import GameStateManager, GameState
from src.pacman.scenes.base import BaseScene
from src.pacman.scenes.common import Direction, Pacman, Pacgum, MazeBoard, MazeBoardState, Pinky
from src.mazegenerator import MazeGenerator

from .guide import Guide
from .instructions_state import TutorialStep, InstructionsState, TutorialState
from .instructions_maze import InstructionsMaze, TOTAL_ROWS, TOTAL_COLS
from enum import Enum, auto


#NOTE: is only for testing the maze board change state remove it later
# from collections.abc import Generator

CAPSULE_TIME: float = 100
FRAME_PASSED = 0
SPEED = 2
DT = 1 / 60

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
        self.__pacgums: list[Pacgum | None] = self.__new_gums()
        self.__guide: Guide = Guide(
            engine=self._engine,
            parent=self.__instructions_maze.maze_background,
            instructions_state=self.__state
        )
        # ************************ START LIVING ENTITIES *************************
        self.__pacman: Pacman = self.__new_pacman()
        self.__maze_board: MazeBoard = self.__new_maze_board()
        self.__pinky: Pinky = self.__new_pinky()
        # ************************ END LIVING ENTITIES *************************
        #NOTE: REMOVE it larter only for debuging
        # self.__DEUG()
        # #TEST: mock data for maze board
        # self.__maze_board_state: Generator[MazeBoardState] = self.__maze_board_states_iter()
        self.__elapsed_time: float = 0.
        self.__add_debug_events()

    # ********************************** UPDATE START ***********************************
    def __debug_update(self, elapsed_time: float) -> None:
        self.__elapsed_time = elapsed_time
        # self.__pacman.update(elapsed_time)

    def __update(self, elapsed_time: float) -> None:
        step_remaining: float = elapsed_time
        # if self.__state.tutorial_state == TutorialState.ACTIVE:
        while step_remaining >= DT:
            step_remaining -= DT
            self.__pacman.update(DT)
        self.__pacman.render(DT)
        # if self.__state.tutorial_state == TutorialState.ACTIVE:
        #     match self.__state.tutorial_step:
        #         case TutorialStep.MOVEMENT:
        #             self.__update_in_movement_step(elapsed_time)
        #         case TutorialStep.COLLECT_GUM:
        #             self.__update_in_collect_pacgums_step(elapsed_time)
        #         case TutorialStep.GHOST_ACTIVATION:
        #             self.__update_in_ghost_activation_step(elapsed_time)
        #         case TutorialStep.COLLECT_SUPER_GUM:
        #             self.__update_in_collect_super_pacgum_step(elapsed_time)
        #         case TutorialStep.DEFEAT:
        #             self.__update_in_defeat_step(elapsed_time)
        #         case TutorialStep.VICTORY:
        #             self.__update_in_victory_step(elapsed_time)
        # else:
        #     self.__guide.update(elapsed_time)
        if self.__state.tutorial_step not in (TutorialStep.VICTORY, TutorialStep.DEFEAT):
            self.__maze_board.update(elapsed_time)


    def __check_pacman_collision_with_pacgums(self) -> None:
        pacman_x, pacman_y = self.__pacman.position_on_maze()
        pacman_col, pacman_row = self.__instructions_maze.maze.x_y_to_col_row(pacman_x, pacman_y)
        if (pacman_col, pacman_row) not in self.__state.eaten_gums_row_col:
            pacgum_idx: int = pacman_row * self.__instructions_maze.total_rows + pacman_col
            pacgum: Pacgum | None = self.__pacgums[pacgum_idx]
            if pacgum and self.__pacman.is_collide(pacgum):
                self.__state.eaten_gums_row_col.append((pacman_col, pacman_row))
                self.__state.eaten_gums_counter += 1
                self.__state.score += self.__state.score_per_pacgum
                self.__maze_board.update_score(self.__state.score)
                self.__pacgums[pacgum_idx] = None
                pacgum.delete()
                del pacgum

    def __check_collision_with_ghost(self) -> None:
        if self.__pacman.is_collide(self.__pinky):
            if self.__state.consumed_hearts == self.__state.total_hearts:
                self.__state.tutorial_step = TutorialStep.DEFEAT
            else:
                self.__state.consumed_hearts += 1
                self.__maze_board.pop_heart()

    def __update_in_movement_step(self, elapsed_time: float) -> None:
        if len(self.__state.pressed_keys) == 4:
            self.__state.tutorial_step = TutorialStep.COLLECT_GUM
            self.__show_pacgums()
            self.__state.tutorial_state = TutorialState.INACTIVE
            self.__guide.mount()
            self.__pacman.pause()
            self.__maze_board.pause_time()
        self.__pacman.update(elapsed_time)

    def __update_in_ghost_activation_step(self, elapsed_time: float) -> None:
        if self.__state.eaten_gums_counter >= 15:
            self.__state.tutorial_step = TutorialStep.COLLECT_SUPER_GUM
            self.__state.tutorial_state = TutorialState.INACTIVE
            self.__guide.mount()
            self.__pacman.pause()
            self.__maze_board.pause_time()
        self.__check_pacman_collision_with_pacgums()
        self.__check_collision_with_ghost()
        self.__pacman.update(elapsed_time)
        self.__pinky.update(elapsed_time) 

    def __update_in_collect_pacgums_step(self, elapsed_time: float) -> None:
        if self.__state.eaten_gums_counter >= 4:
            self.__state.tutorial_step = TutorialStep.GHOST_ACTIVATION
            self.__state.tutorial_state = TutorialState.INACTIVE
            self.__guide.mount()
            self.__pacman.pause()
            self.__maze_board.pause_time()
        self.__check_pacman_collision_with_pacgums()
        self.__pacman.update(elapsed_time)
        self.__pinky.update(elapsed_time) 

    def __update_in_collect_super_pacgum_step(self, elapsed_time: float) -> None:
        if self.__state.is_super_pacgum_collected:
            pass
        self.__check_pacman_collision_with_pacgums()
        self.__check_collision_with_ghost()
        self.__pacman.update(elapsed_time)
        self.__pinky.update(elapsed_time) 

    def __update_in_victory_step(self, _: float) -> None:
        self.__state.tutorial_state = TutorialState.INACTIVE

    def __update_in_defeat_step(self, _: float) -> None:
        self.__state.tutorial_state = TutorialState.INACTIVE

    @override
    def update(self, elapsed_time: float) -> None:
            if DEVLOPEMENT_MODE == DevlopementMode.DEV:
                self.__debug_update(elapsed_time)
            else:
                self.__update(elapsed_time)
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
        for pacgum in self.__pacgums:
            if pacgum:
                pacgum.display()

    # **************************** START EVENTS ********************
    def __resume_game(self) -> None:
        if self.__state.tutorial_state == TutorialState.INACTIVE:
            self.__state.tutorial_state= TutorialState.ACTIVE
            self.__guide.unmount()
            self.__pacman.run()
            self.__maze_board.start_time()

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
    # **************************** END EVENTS ********************

    # ************** START SCENE INSTRUCTIONS COMPONENTS ********************
    def __new_gums(self) -> list[Pacgum | None]:
        pac_gums: list[Pacgum | None] = list()
        for row in range(TOTAL_ROWS):
            for col in range(TOTAL_COLS):
                gum: Pacgum | None = Pacgum(
                    engine=self._engine,
                    parent=self.__instructions_maze.maze_img,
                    position=self.__col_row_to_x_y_on_maze(row, col),
                    size=int(self.__instructions_maze.cell_content_size),
                    is_visible=False
                ) if (row, col) not in self.__instructions_maze.cells_42  else None
                pac_gums.append(gum)
        return pac_gums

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
            position=self.__col_row_to_x_y_on_maze(0, 0),
            size=int(self.__instructions_maze.cell_content_size),
            maze=self.__instructions_maze.maze
        )

    def __new_pinky(self) -> Pinky:
        return Pinky(
            engine=self._engine,
            parent=self.__instructions_maze.maze_img,
            position=self.__col_row_to_x_y_on_maze(3, 3),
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
                total_score=(self.__state.score_per_pacgum * sum(1 for pacgum in self.__pacgums if pacgum)),
                total_hearts=self.__state.total_hearts
            )
        )
        maze_board.pause_time()
        return maze_board

    # ************** END SCENE INSTRUCTIONS COMPONENTS ********************
    def __col_row_to_x_y_on_maze(self, row: int, col: int) -> tuple[int, int]:
        return (
            self.__instructions_maze[row][col].x + self.__instructions_maze.cell_border_size,
            self.__instructions_maze[row][col].y + self.__instructions_maze.cell_border_size
        )

    # DEBUG FUNCTIONS
    def __add_debug_events(self) -> None:
        self._events_container.add_event(key=Key.J, callback = lambda : self.__pacman.update(self.__elapsed_time))
        self._events_container.add_event(key=Key.W, callback=lambda: self.__change_pacman_direction(Key.W))
        self._events_container.add_event(key=Key.UP, callback=lambda: self.__change_pacman_direction(Key.UP))
        self._events_container.add_event(key=Key.DOWN, callback=lambda: self.__change_pacman_direction(Key.DOWN))
        self._events_container.add_event(key=Key.S, callback=lambda: self.__change_pacman_direction(Key.S))
        self._events_container.add_event(key=Key.LEFT, callback=lambda: self.__change_pacman_direction(Key.LEFT))
        self._events_container.add_event(key=Key.D, callback=lambda: self.__change_pacman_direction(Key.D))
        self._events_container.add_event(key=Key.RIGHT, callback=lambda: self.__change_pacman_direction(Key.RIGHT))
        self._events_container.add_event(key=Key.A, callback=lambda: self.__change_pacman_direction(Key.A))
        def on_escape() -> None:
            self.unmount()
            self.__game_state_manager.change_state(GameState.MENU)
        self._events_container.add_event(key=Key.ESC, callback=on_escape)
        self._events_container.add_event(key=Key.ENTER, callback=self.__resume_game)
    # -------------------------------- DEBUG START -----------------------
    #NOTE: Remove it later only for debuging
    # def __DEUG(self) -> None:
    #     self._events_container.add_event(key=Key.J, callback=self.__maze_board.pop_heart)
    #     self._events_container.add_event(key=Key.K, callback=self.__maze_board.generate_new_hearts)
    #     self._events_container.add_event(key=Key.L, callback=self.__change_game_board_state)

    # #TEST: testing the maze board on defferent data
    # def __change_game_board_state(self) -> None:
    #     try:
    #         game_state: MazeBoardState = next(self.__maze_board_state)
    #         self.__maze_board.update_state(game_state)
    #     except StopIteration:
    #         self.__maze_board_state = self.__maze_board_states_iter()
    #         ...
    # def __maze_board_states_iter(self) -> Generator[MazeBoardState]:
    #     maze_board_states: list[MazeBoardState] = [
    #         MazeBoardState(total_score=0, total_time=0, total_hearts=3),
    #         MazeBoardState(total_score=100, total_time=30, total_hearts=3),
    #         MazeBoardState(total_score=200, total_time=60, total_hearts=2),
    #         MazeBoardState(total_score=300, total_time=90, total_hearts=2),
    #         MazeBoardState(total_score=400, total_time=120, total_hearts=1),
    #     ]
    #     for maze_board_state in maze_board_states:
    #         yield maze_board_state

    # -------------------------------- DEBUG END -----------------------

__all__ = ["InstructionsScene"]
