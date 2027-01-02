from typing import override, Literal

from src.core import Engine, ImageType, Key, Container

from src.pacman.game_state import GameStateManager, GameState
from src.pacman.scenes.base import BaseScene
from src.pacman.scenes.common import (
    Direction,
    Pacman,
    Pacgum,
    MazeBoard,
    MazeBoardState,
    PacgumFactory,
    SuperPacgum,
    PacgumType,
    Timer,
    Maze,
)
from src.mazegenerator import MazeGenerator
from .guide import Guide
from .instructions_state import TutorialStep, InstructionsState, TutorialState
from .instructions_maze import InstructionsMaze, TOTAL_ROWS, TOTAL_COLS
from .result_component import ResultComponent, ResultButtonType
from .my_blinky import Blinky, GhostState


class EntityManager:
    def __init__(
        self, engine: Engine, total_rows: int, total_cols: int
    ) -> None:
        self.__engine: Engine
        self.__total_rows: int = total_rows
        self.__total_cols: int = total_cols


class InstructionsScene(BaseScene):

    __SUPER_PACGUMS_ROWS_COLS: list[tuple[int, int]] = [
        (0, 0),
        (TOTAL_COLS - 1, 0),
        (0, TOTAL_ROWS - 1),
        (TOTAL_COLS - 1, TOTAL_ROWS - 1),
    ]
    __TOTAL_42_CELLS = 18
    __PACMAN_START_ROW = (TOTAL_ROWS - 1) // 2
    __PACMAN_START_COL = (TOTAL_COLS - 1) // 2

    def __init__(
        self, engine: Engine, game_state_manager: GameStateManager
    ) -> None:
        super().__init__(engine=engine)
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__scene_container: Container = self.__new_scene_container()
        self.__maze_generator: MazeGenerator = MazeGenerator(
            size=(TOTAL_COLS, TOTAL_ROWS)
        )
        self.__instructions_maze: InstructionsMaze = InstructionsMaze(
            engine=self._engine,
            parent=self.__scene_container,
            maze_generator=self.__maze_generator,
        )
        self.__state: InstructionsState = InstructionsState(
            total_pacgums=self.__get_total_pacgums()
        )
        self.__pacgum_factory: PacgumFactory = PacgumFactory(
            engine=self._engine,
            parent=self.__instructions_maze.maze_img,
        )
        self.__super_pacgums: list[SuperPacgum] = self.__new_super_pacgums()
        self.__pacgums: list[Pacgum | None] = self.__new_pacgums()
        self.__pacman: Pacman = self.__new_pacman()
        self.__blinky: Blinky = self.__new_blinky()
        self.__maze_board: MazeBoard = MazeBoard(
            engine=self._engine,
            maze=self.__instructions_maze.maze,
            state=self.__maze_board_default_state,
        )
        self.__timer: Timer = Timer(
            engine=engine,
            parent=self.__instructions_maze.maze_img
        )
        self.__result_component: ResultComponent | None = None
        self.__guide: Guide = Guide(
            engine=self._engine,
            parent=self.__instructions_maze.maze_background,
            instructions_state=self.__state,
        )

    @override
    def update(self) -> None:
        self.__instructions_maze.update()
        if self.__state.tutorial_state == TutorialState.INACTIVE:
            return
        match self.__state.tutorial_step:
            case TutorialStep.MOVEMENT:
                if len(self.__state.pressed_keys) == 4:
                    self.__state.tutorial_step = TutorialStep.PACGUM
                    for pacgum in self.__pacgums:
                        if pacgum:
                            pacgum.mount()
                    self.__state.tutorial_state = TutorialState.INACTIVE
                    self.__guide.mount()
                else:
                    self.__pacman.update()
            case TutorialStep.PACGUM:
                if self.__state.eaten_gums_counter >= 5:
                    self.__state.tutorial_step = TutorialStep.GHOST_CHASE
                else:
                    self.__detect_collision_with_pacgums()
                    self.__pacman.update()
            case TutorialStep.GHOST_CHASE:
                self.__show_super_pacgums()
                self.__blinky.mount()
                self.__guide.mount()
                self.__state.tutorial_step = TutorialStep.SUPER_PACGUM
                self.__state.tutorial_state = TutorialState.INACTIVE
            case TutorialStep.SUPER_PACGUM:
                self.__guide.mount()
                self.__state.tutorial_step = TutorialStep.TIME_ACTIVATION
                self.__state.tutorial_state = TutorialState.INACTIVE
            case TutorialStep.TIME_ACTIVATION:
                self.__guide.mount()
                self.__maze_board.start_time()
                self.__state.tutorial_state = TutorialState.INACTIVE
                self.__state.tutorial_step = TutorialStep.GAME_PLAY
            case TutorialStep.GHOST_EATEN:
                self.__guide.mount()
                self.__state.tutorial_state = TutorialState.INACTIVE
            case TutorialStep.EAT_SUPER_PACGUM:
                if not self.__state.is_super_pacgum_collected:
                    self.__guide.mount()
                    self.__state.is_super_pacgum_collected = True
                    self.__state.tutorial_state = TutorialState.INACTIVE
                self.__state.tutorial_step = (
                    TutorialStep.SUPER_PACGUM_ACTIVATION
                )
                self.__blinky.change_state(GhostState.RUNNING)
                self.__maze_board.start_super_pacgum_time()
            case TutorialStep.SUPER_PACGUM_ACTIVATION:
                self.__state.super_pacgum_remaining_time -= (
                    self._engine.delta_time
                )
                if self.__state.super_pacgum_remaining_time > 0:
                    self.__pacman.update()
                    self.__blinky.update()
                    self.__detect_collision_with_ghost()
                    self.__detect_collision_with_pacgums()
                    self.__detect_collision_with_super_pacgums()
                    self.__maze_board.update()
                else:
                    self.__blinky.change_state(GhostState.CHASING)
                    self.__state.tutorial_step = TutorialStep.GAME_PLAY
                self.__check_game_over()
            case TutorialStep.PLAYER_RESPAWN:
                if not self.__state.is_game_play_activated:
                    self.__guide.mount()
                    self.__state.tutorial_state = TutorialState.INACTIVE
                    self.__state.is_game_play_activated = True
                else:
                    self.__timer.mount()
                    self.__state.tutorial_step = (
                        TutorialStep.RESPAWN_TIME_CLOCK
                    )
            case TutorialStep.RESPAWN_TIME_CLOCK:
                delta_time = self._engine.delta_time
                if (
                    self.__state.respawn_time_counter + delta_time
                    <= self.__state.time_to_respawn
                ):
                    self.__state.respawn_time_counter += delta_time
                    if not self.__instructions_maze.is_shaking():
                        self.__blinky.update()
                else:
                    self.__state.respawn_time_counter = 0.0
                    x, y = self.__col_row_to_x_y_on_maze(
                        self.__PACMAN_START_COL, self.__PACMAN_START_ROW
                    )
                    self.__pacman.set_position(x, y)
                    self.__timer.unmount()
                    self.__state.tutorial_step = TutorialStep.GAME_PLAY
            case TutorialStep.GAME_PLAY:
                self.__detect_collision_with_pacgums()
                self.__detect_collision_with_super_pacgums()
                self.__detect_collision_with_ghost()
                self.__pacman.update()
                self.__blinky.update()
                if (
                    self.__state.eaten_gums_counter
                    >= self.__state.total_pacgums
                ):
                    self.__state.tutorial_step = TutorialStep.VICTORY
                if self.__maze_board.time_passed >= self.__state.total_time:
                    self.__state.tutorial_step = TutorialStep.DEFEAT
            case TutorialStep.DEFEAT | TutorialStep.VICTORY:
                self.__result_component = ResultComponent(
                    engine=self._engine,
                    parent=self.__instructions_maze.maze_img,
                    status=self.__state.tutorial_step,
                )
                self.__result_component.mount()
                self.__state.tutorial_state = TutorialState.INACTIVE
                self.__check_game_over()

    def __check_game_over(self) -> None:
        if self.__state.eaten_gums_counter >= self.__state.total_pacgums:
            self.__state.tutorial_step = TutorialStep.VICTORY
        if self.__maze_board.time_passed >= self.__state.total_time:
            self.__state.tutorial_step = TutorialStep.DEFEAT

    def __up_down_events(
        self, key: Literal[Key.UP, Key.DOWN] | None = None
    ) -> None:
        if (
            self.__state.tutorial_step
            in (TutorialStep.DEFEAT, TutorialStep.VICTORY)
            and self.__result_component is not None
        ):
            self.__result_component.change_active_button()
        elif key == Key.UP:
            self.__change_pacman_direction(Key.UP)
        elif key == Key.DOWN:
            self.__change_pacman_direction(Key.DOWN)

    def __get_total_pacgums(self) -> int:
        total_cols, total_rows = (
            self.__instructions_maze.total_cols,
            self.__instructions_maze.total_rows,
        )
        if (
            self.__instructions_maze.total_cols < 14
            or self.__instructions_maze.total_rows < 14
        ):
            return total_rows * total_cols
        return total_rows * total_cols - self.__TOTAL_42_CELLS

    @override
    def render(self) -> None:
        match self.__state.tutorial_state:
            case TutorialState.INACTIVE:
                if self.__state.tutorial_step not in (
                    TutorialStep.DEFEAT,
                    TutorialStep.VICTORY,
                ):
                    self.__guide.render()
                if (
                    self.__state.tutorial_step
                    in (TutorialStep.DEFEAT, TutorialStep.VICTORY)
                    and self.__result_component is not None
                ):
                    self.__result_component.render()
            case TutorialState.ACTIVE:
                match self.__state.tutorial_step:
                    case (
                        TutorialStep.GAME_PLAY
                        | TutorialStep.SUPER_PACGUM_ACTIVATION
                    ):
                        for super_pacgum in self.__super_pacgums:
                            if not super_pacgum.is_eaten:
                                super_pacgum.render()
                        self.__blinky.render()
                        self.__pacman.render()
                        self.__maze_board.render()
                    case TutorialStep.RESPAWN_TIME_CLOCK:
                        self.__timer.render()
                        self.__maze_board.render()
                        self.__blinky.render()
                    case TutorialStep.PACGUM | TutorialStep.MOVEMENT:
                        self.__pacman.render()
                    case _:
                        ...
        self.__instructions_maze.render()

    @override
    def mount(self) -> None:
        super().mount()
        self.__reset()
        self.__scene_container.mount()
        self.__instructions_maze.mount()
        self.__maze_board.mount()
        self.__pacman.mount()
        if not self.__state.is_maze_generated:
            self.__add_scene_events()
            self.__state.is_maze_generated = True
            self.__maze_generator.generate()
            self.__instructions_maze.draw()
        self.__guide.mount()

    @override
    def unmount(self) -> None:
        super().unmount()
        self.__scene_container.unmount()
        self.__instructions_maze.unmount()
        self.__maze_board.unmount()
        self.__guide.unmount()
        self.__pacman.unmount()
        if self.__result_component is not None:
            self.__result_component.unmount()
        for pacgum in self.__pacgums:
            if pacgum:
                pacgum.unmount()
        if self.__state.tutorial_step == TutorialStep.RESPAWN_TIME_CLOCK:
            self.__timer.unmount()

        # **************************** START EVENTS ********************
        for super_pacgum in self.__super_pacgums:
            super_pacgum.unmount()
        self.__blinky.unmount()

    def __on_press_enter(self) -> None:
        is_game_over: bool = self.__state.tutorial_step in (
            TutorialStep.DEFEAT,
            TutorialStep.VICTORY,
        )
        if (
            self.__state.tutorial_state == TutorialState.INACTIVE
            and not is_game_over
        ):
            self.__state.tutorial_state = TutorialState.ACTIVE
            self.__guide.unmount()
        elif is_game_over and self.__result_component is not None:
            match self.__result_component.active_button:
                case ResultButtonType.BACK_TO_MENU:
                    self.__back_to_menu()
                case ResultButtonType.RESTART:
                    self.__reset()
                    self.__guide.mount()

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

    def __back_to_menu(self) -> None:
        self.unmount()
        self.__game_state_manager.change_state(GameState.MENU)

    def __add_scene_events(self) -> None:
        self._events_container.add_event(
            key=Key.W, callback=lambda: self.__change_pacman_direction(Key.W)
        )
        self._events_container.add_event(
            key=Key.UP, callback=lambda: self.__up_down_events(Key.UP)
        )
        self._events_container.add_event(
            key=Key.DOWN, callback=lambda: self.__up_down_events(Key.DOWN)
        )
        self._events_container.add_event(
            key=Key.S, callback=lambda: self.__change_pacman_direction(Key.S)
        )
        self._events_container.add_event(
            key=Key.LEFT,
            callback=lambda: self.__change_pacman_direction(Key.LEFT),
        )
        self._events_container.add_event(
            key=Key.D, callback=lambda: self.__change_pacman_direction(Key.D)
        )
        self._events_container.add_event(
            key=Key.RIGHT,
            callback=lambda: self.__change_pacman_direction(Key.RIGHT),
        )
        self._events_container.add_event(
            key=Key.A, callback=lambda: self.__change_pacman_direction(Key.A)
        )
        self._events_container.add_event(
            key=Key.ESC, callback=self.__back_to_menu
        )
        self._events_container.add_event(
            key=Key.ENTER, callback=self.__on_press_enter
        )

    # **************************** END EVENTS ********************

    # ************** START SCENE INSTRUCTIONS COMPONENTS ********************
    def __new_pacgums(self) -> list[Pacgum | None]:
        pacgums: list[Pacgum | None] = list()
        for row in range(TOTAL_ROWS):
            for col in range(TOTAL_COLS):
                if (col, row) not in self.__instructions_maze.cells_42 and (
                    col,
                    row,
                ) not in self.__SUPER_PACGUMS_ROWS_COLS:
                    gum: Pacgum = self.__pacgum_factory.create(
                        pacgum_type=PacgumType.REGULAR,
                        position=self.__col_row_to_x_y_on_maze(col, row),
                        size=self.__instructions_maze.cell_content_size,
                        z_index=1,
                    )
                    pacgums.append(gum)
                else:
                    pacgums.append(None)
        return pacgums

    def __new_scene_container(self) -> Container:
        window_width, window_height = self._engine.window_dimension
        return (
            self._engine.new_image(
                image_type=ImageType.CONTAINER,
                width=window_width,
                height=window_height,
                position=(0, 0),
            )
            .set_parent()
            .create()
        )

    def __new_pacman(self) -> Pacman:
        return Pacman(
            engine=self._engine,
            parent=self.__instructions_maze.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                self.__PACMAN_START_COL,
                self.__PACMAN_START_ROW,
            ),
            size=int(self.__instructions_maze.cell_content_size),
            maze=self.__instructions_maze.maze,
        )

    def __new_blinky(self) -> Blinky:
        return Blinky(
            engine=self._engine,
            parent=self.__instructions_maze.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                self.__instructions_maze.maze.total_cols - 1,
                self.__instructions_maze.total_rows - 1,
            ),
            size=int(self.__instructions_maze.cell_content_size),
            maze=self.__instructions_maze.maze,
            target_position=self.__pacman.position(),
        )

    @property
    def __maze_board_default_state(self) -> MazeBoardState:
        state = MazeBoardState(
            total_time=self.__state.total_time,
            total_pacgums=self.__get_total_pacgums(),
            total_hearts=self.__state.total_hearts,
            time_per_super_pacgum=self.__state.super_pacgum_time,
        )
        return state

    def __new_super_pacgums(self) -> list[SuperPacgum]:
        super_pacgums: list[SuperPacgum] = list()
        for col, row in self.__SUPER_PACGUMS_ROWS_COLS:
            gum: SuperPacgum = self.__pacgum_factory.create(
                size=self.__instructions_maze.cell_content_size,
                position=self.__col_row_to_x_y_on_maze(col, row),
                pacgum_type=PacgumType.SUPER,
            )
            super_pacgums.append(gum)
        return super_pacgums

    def __show_super_pacgums(self) -> None:
        for super_pacgum in self.__super_pacgums:
            super_pacgum.mount()

    def __detect_collision_with_super_pacgums(self) -> None:
        for super_pacgum in self.__super_pacgums:
            if (
                self.__pacman.is_collide(super_pacgum)
                and not super_pacgum.is_eaten
            ):
                super_pacgum.unmount()
                super_pacgum.set_is_eaten(True)
                self.__state.tutorial_step = TutorialStep.EAT_SUPER_PACGUM
                self.__state.super_pacgum_remaining_time = (
                    self.__state.super_pacgum_time
                )
                self.__state.eaten_gums_counter += 1
                self.__state.score += self.__state.score_per_super_pacgum
                self.__maze_board.update_score(self.__state.score)

    def __detect_collision_with_ghost(self) -> None:
        if self.__pacman.is_collide(self.__blinky):
            match self.__state.tutorial_step:
                case TutorialStep.GAME_PLAY:
                    self.__state.consumed_hearts += 1
                    if (
                        self.__state.consumed_hearts
                        < self.__state.total_hearts
                    ):
                        self.__state.tutorial_step = (
                            TutorialStep.PLAYER_RESPAWN
                        )
                        self.__instructions_maze.shake()
                    else:
                        self.__state.tutorial_step = TutorialStep.DEFEAT
                    self.__maze_board.pop_heart()
                case TutorialStep.SUPER_PACGUM_ACTIVATION:
                    self.__state.score += self.__state.ghost_score
                    self.__blinky.set_position(
                        *self.__col_row_to_x_y_on_maze(0, 0)
                    )
                    self.__maze_board.update_score(self.__state.score)
                case _:
                    ...

    def __detect_collision_with_pacgums(self) -> None:
        maze: Maze = self.__instructions_maze.maze
        pacman_x, pacman_y = self.__pacman.position_on_maze()
        pacman_col, pacman_row = maze.x_y_to_col_row(x=pacman_x, y=pacman_y)
        pacgum_idx: int = (
            pacman_row * self.__instructions_maze.total_cols + pacman_col
        )
        pacgum: Pacgum | None = self.__pacgums[pacgum_idx]
        if (
            pacgum is not None
            and not pacgum.is_eaten
            and self.__pacman.is_collide(pacgum)
        ):
            self.__state.eaten_gums_counter += 1
            self.__state.score += self.__state.score_per_pacgum
            self.__maze_board.update_pacgums(self.__state.eaten_gums_counter)
            self.__maze_board.update_score(self.__state.score)
            pacgum.set_is_eaten(True)
            pacgum.unmount()

    def __col_row_to_x_y_on_maze(self, col: int, row: int) -> tuple[int, int]:
        border_size: int = self.__instructions_maze.cell_border_size
        return (
            self.__instructions_maze[row][col].x + border_size,
            self.__instructions_maze[row][col].y + border_size,
        )

    def __reset(self) -> None:
        self.__state = InstructionsState(
            total_pacgums=self.__get_total_pacgums()
        )
        self.__guide.set_instructions_state(self.__state)
        self.__guide.unmount()
        for pacgum in self.__pacgums:
            if pacgum:
                pacgum.unmount()
                pacgum.set_is_eaten(False)
        for super_pacgum in self.__super_pacgums:
            super_pacgum.unmount()
            super_pacgum.set_is_eaten(False)
        self.__maze_board.set_state(self.__maze_board_default_state)
        if self.__result_component is not None:
            self.__result_component.delete()
            self.__result_component = None
        self.__pacman.set_position(
            *self.__col_row_to_x_y_on_maze(
                self.__PACMAN_START_COL, self.__PACMAN_START_ROW
            )
        )
        self.__blinky.set_position(*self.__col_row_to_x_y_on_maze(0, 0))
        self.__blinky.unmount()


__all__ = ["InstructionsScene"]
