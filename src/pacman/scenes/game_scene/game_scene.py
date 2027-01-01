from functools import partial
from string import ascii_uppercase
import logging
import time
from enum import IntEnum
from typing import cast, override
from src.pacman.scenes.base import BaseScene
from src.core import Engine, PixelImage, RgbColors, ImageType, Key
from src.pacman.game_state import GameState, GameStateManager
from src.pacman.validation_models import PlayerScoreModel
from src.pacman.scenes.common import (
    MazeBoard,
    MazeBoardState,
    Pacgum,
    PacgumType,
    SuperPacgum,
    PacgumFactory,
    Pacman,
    Pinky,
    Blinky,
    Direction,
    Clyde,
    Inky,
    Timer,
)

from .maze_game import MazeGame, MazeLoadError
from .game_play_state import GamePlayState
from .overlays import (
    CheatOverlay,
    DefeatOverlay,
    InputOverlay,
    NextLevelOverlay,
    PausedOverlay,
    ResultOverlay,
    StartOverlay,
    VictoryOverlay,
)
from src.pacman.scenes.common.entities import GhostState
from src.pacman.scenes.common.entities import PacmanState


class DigitKey(IntEnum):
    """GLFW number-row keys missing from the shared Key enum."""

    ZERO = 48
    ONE = 49
    TWO = 50
    THREE = 51
    FOUR = 52
    FIVE = 53
    SIX = 54
    SEVEN = 55
    EIGHT = 56
    NINE = 57


class GameScene(BaseScene):
    """Run the configured levels and handle scoring, overlays and input."""

    CHASING_PER_SECOND: float = 5.0
    RESPAWN_PER_SECOND: float = 3.0

    def __init__(
        self, engine: Engine, game_state_manager: GameStateManager
    ) -> None:
        super().__init__(engine=engine)
        self.__game_state_manager = game_state_manager
        self.__bind_controls()

    def __load_level(self) -> None:
        """Build the current configured level and reset level-local state."""
        manager = self.__game_state_manager
        level = manager.current_level
        self.__scene_container = self.__new_scene_container()
        self.__maze_game = MazeGame(
            engine=self._engine,
            parent=self.__scene_container,
            level=level,
            seed=manager.config.maze.seed if manager.level_index == 0 else 0,
        )
        self.__spawn_cell = self.__maze_game.center_cell()
        self.__eaten_pacgums = 0
        self.__maze_board = self.__new_maze_board()
        self.__corners = tuple(
            (col, row)
            for row in (0, level.total_rows - 1)
            for col in (0, level.total_cols - 1)
        )
        self.__state = (
            GamePlayState.START
            if manager.level_index == 0
            else GamePlayState.NEXT_LEVEL
        )

        self.__pacgum_factory: PacgumFactory = PacgumFactory(
            engine=self._engine, parent=self.__maze_game.maze_img
        )

        self.__super_pacgums: list[SuperPacgum] = self.__new_super_pacgums()
        self.__pacgums: list[Pacgum | None] = self.__new_pacgums()
        self.__pacgum_multiplier = 1
        self.__super_pacgum_multiplier = 1
        self.__ghost_multiplier = 1

        self.__pacman: Pacman = self.__new_pacman()
        self.__blinky: Blinky = self.__new_blinky()
        self.__pinky: Pinky = self.__new_pinky()
        self.__clyde: Clyde = self.__new_clyde()
        self.__inky: Inky = self.__new_inky()
        self.__moving_ghosts: tuple[Blinky | Pinky | Inky | Clyde, ...] = (
            self.__blinky,
            self.__pinky,
            self.__inky,
            self.__clyde,
        )

        self.__timer: Timer = Timer(
            engine=self._engine, parent=self.__maze_game.maze_img
        )
        self.__start_overlay: StartOverlay = StartOverlay(
            engine=self._engine, parent=self.__scene_container
        )
        self.__next_level_overlay: NextLevelOverlay = NextLevelOverlay(
            engine=self._engine, parent=self.__maze_game.maze_img
        )
        self.__paused_overlay: PausedOverlay = PausedOverlay(
            engine=self._engine, parent=self.__maze_game.maze_img
        )
        self.__result_overlay: ResultOverlay | None = None
        self.__input_overlay: InputOverlay = InputOverlay(
            engine=self._engine, parent=self.__maze_game.maze_img
        )

        self.__cheat_overlay = CheatOverlay(
            engine=self._engine, parent=self.__scene_container
        )
        self.__permanent_chasing = False
        self.__previous_state = GamePlayState.RUNNING

        self.__restart_after_score = False
        self.__eaten_super_pacgum_start_time: float | None = None

        self.__start_overlay_start_time: float | None = None
        self.__start_text_visible: bool = True

        self.__respawn_remaining: float | None = None
        self.__respawn_ghost_start_times: dict[
            Blinky | Pinky | Inky | Clyde, float
        ] = {}

    def __new_super_pacgums(self) -> list[SuperPacgum]:
        super_pacgums: list[SuperPacgum] = list()
        for col, row in self.__corners:
            gum: SuperPacgum = self.__pacgum_factory.create(
                size=self.__maze_game.cell_content_size,
                position=self.__col_row_to_x_y_on_maze(col, row),
                pacgum_type=PacgumType.SUPER,
            )
            super_pacgums.append(gum)
        return super_pacgums

    def __show_pacgums(self) -> None:
        for pacgum in self.__pacgums:
            if pacgum:
                pacgum.mount()

    def __show_super_pacgums(self) -> None:
        for super_pacgum in self.__super_pacgums:
            super_pacgum.mount()

    def __new_pacgums(self) -> list[Pacgum | None]:
        pacgums: list[Pacgum | None] = list()
        for row in range(self.__maze_game.total_rows):
            for col in range(self.__maze_game.total_cols):
                if (
                    (col, row) not in self.__maze_game.cells_42
                    and (col, row) != self.__spawn_cell
                    and (col, row) not in self.__corners
                ):
                    gum: Pacgum = self.__pacgum_factory.create(
                        pacgum_type=PacgumType.REGULAR,
                        position=self.__col_row_to_x_y_on_maze(col, row),
                        size=self.__maze_game.cell_content_size,
                        z_index=1,
                    )
                    pacgums.append(gum)
                else:
                    pacgums.append(None)
        return pacgums

    def __new_maze_board(self) -> MazeBoard:
        level = self.__game_state_manager.current_level
        maze_board: MazeBoard = MazeBoard(
            engine=self._engine,
            maze=self.__maze_game.maze,
            state=MazeBoardState(
                total_time=level.level_max_time,
                total_hearts=self.__game_state_manager.lives,
            ),
        )
        maze_board.pause_time()
        return maze_board

    @override
    def mount(self) -> None:
        """Load on entry so a generator failure can return to the menu."""
        try:
            self.__load_level()
        except MazeLoadError as error:
            self.__scene_container.delete()
            logging.error(
                "Cannot load level %d: %s",
                self.__game_state_manager.level_index + 1,
                error,
            )
            self.__game_state_manager.reset_game()
            self.__game_state_manager.change_state(GameState.MENU)
            return
        super().mount()
        self.__scene_container.mount()
        self.__maze_game.mount()
        self.__maze_board.mount()
        self.__maze_board.update_points(self.__game_state_manager.score)
        self.__show_super_pacgums()
        self.__show_pacgums()
        self.__pacman.mount()
        for ghost in self.__moving_ghosts:
            ghost.mount()
        if self.__state == GamePlayState.START:
            self.__start_overlay.mount()
        elif self.__state == GamePlayState.NEXT_LEVEL:
            self.__next_level_overlay.mount()
        self.__maze_game.draw()

    @override
    def unmount(self) -> None:
        """Release the level before loading a new one or leaving play."""
        if not self.is_visible:
            return
        super().unmount()
        self.__start_overlay.unmount()
        self.__next_level_overlay.unmount()
        self.__paused_overlay.unmount()
        if (
            self.__respawn_remaining is not None
            and self.__respawn_remaining > 0
        ):
            self.__timer.unmount()
        self.__respawn_remaining = None
        if self.__result_overlay is not None:
            self.__result_overlay.unmount()
        self.__input_overlay.unmount()
        self.__cheat_overlay.unmount()
        for ghost in self.__moving_ghosts:
            ghost.unmount()
        self.__pacman.unmount()
        for pacgum in self.__pacgums:
            if pacgum is not None:
                pacgum.unmount()
        for super_pacgum in self.__super_pacgums:
            super_pacgum.unmount()
        self.__maze_board.unmount()
        self.__maze_game.unmount()
        self.__scene_container.unmount()
        self.__scene_container.delete()

    @override
    def update(self) -> None:
        if not self.is_visible:
            return
        match self.__state:
            case GamePlayState.START:
                self.__update_in_start_state()
            case GamePlayState.RUNNING:
                if self.__permanent_chasing or self.__super_pacgum_active():
                    self.__enter_chasing()
                    return
                self.__update_in_running_state()
            case GamePlayState.CHASING:
                if (
                    not self.__permanent_chasing
                    and not self.__super_pacgum_active()
                ):
                    self.__enter_running()
                    return
                self.__update_in_running_state()
            case GamePlayState.PACMAN_RESPAWN:
                self.__update_in_pacman_respawn_state()
            case GamePlayState.INPUT:
                self.__input_overlay.update()

    def __update_in_pacman_respawn_state(self) -> None:
        if self.__respawn_remaining is None:
            self.__timer.mount()
            self.__respawn_remaining = self.RESPAWN_PER_SECOND

            for ghost in self.__moving_ghosts:
                if ghost not in self.__respawn_ghost_start_times:
                    ghost.change_state(GhostState.RANDOM)
        elif self.__respawn_remaining > 0:
            self.__respawn_remaining -= self._engine.delta_time
            if self.__respawn_remaining <= 1e-9:
                self.__respawn_remaining = 0.0
                self.__timer.unmount()

        for ghost in self.__moving_ghosts:
            ghost.update()

        if self.__respawn_remaining == 0 and all(
            not self.__pacman.is_collide(ghost)
            for ghost in self.__moving_ghosts
            if ghost not in self.__respawn_ghost_start_times
        ):
            self.__respawn_remaining = None
            self.__state = GamePlayState.RUNNING
            self.__pacman.change_state(PacmanState.NORMAL)
            for ghost in self.__moving_ghosts:
                if ghost not in self.__respawn_ghost_start_times:
                    ghost.change_state(GhostState.NORMAL)

    def __update_in_start_state(self) -> None:
        if self.__start_overlay_start_time is None:
            self.__start_overlay_start_time = time.time()

        elapsed = time.time() - self.__start_overlay_start_time
        visible = elapsed % 2 <= 1.0
        if visible != self.__start_text_visible:
            self.__start_overlay.update_text("START" if visible else "")
            self.__start_text_visible = visible

    def __super_pacgum_active(self) -> bool:
        start = self.__eaten_super_pacgum_start_time
        return (
            start is not None
            and self.__maze_board.time_passed < start + self.CHASING_PER_SECOND
        )

    def __enter_chasing(self) -> None:
        self.__pacman.change_state(PacmanState.EATEN_SUPER_PACGUM)
        for ghost in self.__moving_ghosts:
            if ghost not in self.__respawn_ghost_start_times:
                ghost.change_state(GhostState.FRIGHTENED)
        self.__state = GamePlayState.CHASING

    def __enter_running(self) -> None:
        self.__pacman.change_state(PacmanState.RUNNING)
        for ghost in self.__moving_ghosts:
            if ghost not in self.__respawn_ghost_start_times:
                ghost.change_state(GhostState.NORMAL)
        self.__eaten_super_pacgum_start_time = None
        self.__state = GamePlayState.RUNNING

    def __check_pacman_collision_with_super_pacgum(self) -> None:
        for idx, super_gum in enumerate(self.__super_pacgums):
            if self.__pacman.is_collide(super_gum):
                super_gum.delete()
                score = self.__game_state_manager.config.score
                self.__record_pacgum(
                    score.points_per_super_pacgum
                    * self.__super_pacgum_multiplier
                )
                self.__eaten_super_pacgum_start_time = (
                    self.__maze_board.time_passed
                )
                self.__enter_chasing()
                del self.__super_pacgums[idx]
                break

    def __check_pacman_collision_with_ghosts(self) -> None:
        collided_ghosts = [
            ghost
            for ghost in self.__moving_ghosts
            if ghost not in self.__respawn_ghost_start_times
            and self.__pacman.is_collide(ghost)
        ]
        if collided_ghosts:
            if self.__state == GamePlayState.RUNNING:
                self.__game_state_manager.lose_life()
                self.__maze_board.pop_heart()
                if self.__game_state_manager.lives <= 0:
                    self.__defeat()
                    return
                self.__state = GamePlayState.PACMAN_RESPAWN
                self.__pacman.change_direction(None)
                self.__pacman.set_position(
                    *self.__col_row_to_x_y_on_maze(*self.__spawn_cell)
                )
                self.__pacman.change_state(PacmanState.RESPAWN)
                for ghost in self.__moving_ghosts:
                    if ghost not in self.__respawn_ghost_start_times:
                        ghost.change_state(GhostState.PACMAN_RESPAWN)
            elif self.__state == GamePlayState.CHASING:
                for ghost in collided_ghosts:
                    self.__add_points(
                        self.__game_state_manager.config.score.points_per_ghost
                        * self.__ghost_multiplier
                    )
                    ghost.change_state(GhostState.RESPAWN)
                    self.__respawn_ghost_start_times[ghost] = (
                        self.__maze_board.time_passed
                    )

    def __defeat(self) -> None:
        self.__maze_board.pause_time()
        self.__state = GamePlayState.DEFEAT
        self.__result_overlay = DefeatOverlay(
            self._engine, self.__maze_game.maze_img
        )
        self.__result_overlay.mount(self.__game_state_manager.score)

    def __update_in_running_state(self) -> None:
        if (
            self.__maze_board.time_passed
            >= self.__game_state_manager.current_level.level_max_time
        ):
            self.__defeat()
            return

        for ghost, respawn_start_time in tuple(
            self.__respawn_ghost_start_times.items()
        ):
            if (
                self.__maze_board.time_passed
                >= respawn_start_time + self.RESPAWN_PER_SECOND
            ):
                ghost.change_state(
                    GhostState.FRIGHTENED
                    if self.__state == GamePlayState.CHASING
                    else GhostState.NORMAL
                )
                del self.__respawn_ghost_start_times[ghost]

        self.__check_pacman_collision_with_pacgums()
        self.__check_pacman_collision_with_super_pacgum()
        if not self.__super_pacgums and all(
            gum is None for gum in self.__pacgums
        ):
            self.__maze_board.pause_time()
            if self.__game_state_manager.advance_level():
                self.unmount()
                self.mount()
            else:
                self.__state = GamePlayState.VICTORY
                self.__result_overlay = VictoryOverlay(
                    self._engine, self.__maze_game.maze_img
                )
                self.__result_overlay.mount(self.__game_state_manager.score)
            return

        self.__check_pacman_collision_with_ghosts()
        if self.__state in (
            GamePlayState.DEFEAT,
            GamePlayState.PACMAN_RESPAWN,
        ):
            return

        for ghost in self.__moving_ghosts:
            ghost.update()
        self.__pacman.update()

    def __show_name_entry(self) -> None:
        """Offer score submission after either outcome."""
        self.__input_overlay.update_message(
            f"FINAL SCORE {self.__game_state_manager.score}"
        )
        self.__input_overlay.mount()
        self.__state = GamePlayState.INPUT

    def __check_pacman_collision_with_pacgums(self) -> None:
        pacman_x, pacman_y = self.__pacman.position_on_maze()
        maze = self.__maze_game.maze
        half_size = maze.cell_content_size // 2

        col, row = maze.x_y_to_col_row(
            x=pacman_x + half_size, y=pacman_y + half_size
        )

        if not (0 <= col < maze.total_cols and 0 <= row < maze.total_rows):
            return

        idx = row * maze.total_cols + col
        pacgum = self.__pacgums[idx]

        if pacgum is not None and self.__pacman.is_collide(pacgum):
            pacgum.delete()
            self.__pacgums[idx] = None
            self.__record_pacgum(
                self.__game_state_manager.config.score.points_per_pacgum
                * self.__pacgum_multiplier
            )

    def __record_pacgum(self, points: int) -> None:
        self.__eaten_pacgums += 1
        self.__maze_board.update_pacgums(self.__eaten_pacgums)
        self.__add_points(points)

    def __add_points(self, points: int) -> None:
        self.__game_state_manager.add_points(points)
        self.__maze_board.update_points(self.__game_state_manager.score)

    @override
    def render(self) -> None:
        if self.__result_overlay is not None:
            self.__result_overlay.render()
        self.__maze_board.render()
        self.__pacman.render()

        for super_pacgum in self.__super_pacgums:
            super_pacgum.render()

        for ghost in self.__moving_ghosts:
            ghost.render()
        if (
            self.__respawn_remaining is not None
            and self.__respawn_remaining > 0
        ):
            self.__timer.render()

    def __new_scene_container(self) -> PixelImage:
        window_width, window_height = self._engine.window_dimension
        container = (
            self._engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=window_width,
                height=window_height,
                position=(0, 0),
            )
            .set_parent()
            .create()
        )
        container.add_text(
            text=self._engine.new_text(
                text=f"LEVEL {self.__game_state_manager.level_index + 1}",
                font_size=30,
                color=RgbColors.WHITE,
            ).center_y(),
            position=(0.035, 0.89),
        )
        return container

    def __col_row_to_x_y_on_maze(self, col: int, row: int) -> tuple[int, int]:
        return (
            self.__maze_game[row][col].x + self.__maze_game.cell_border_size,
            self.__maze_game[row][col].y + self.__maze_game.cell_border_size,
        )

    def __new_pacman(self) -> Pacman:
        return Pacman(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(*self.__spawn_cell),
            size=int(self.__maze_game.cell_content_size),
            maze=self.__maze_game.maze,
        )

    def __new_pinky(self) -> Pinky:
        return Pinky(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                self.__maze_game.maze.total_cols - 1, 0
            ),
            size=self.__maze_game.cell_content_size,
            maze=self.__maze_game.maze,
            pacman=self.__pacman,
        )

    def __new_blinky(self) -> Blinky:
        return Blinky(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(0, 0),
            size=int(self.__maze_game.cell_content_size),
            maze=self.__maze_game.maze,
            pacman=self.__pacman,
        )

    def __new_clyde(self) -> Clyde:
        return Clyde(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                self.__maze_game.maze.total_cols - 1,
                self.__maze_game.maze.total_rows - 1,
            ),
            size=self.__maze_game.cell_content_size,
            maze=self.__maze_game.maze,
            pacman=self.__pacman,
        )

    def __new_inky(self) -> Inky:
        return Inky(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                0, self.__maze_game.maze.total_rows - 1
            ),
            size=self.__maze_game.cell_content_size,
            maze=self.__maze_game.maze,
            pacman=self.__pacman,
        )

    def __open_cheat(self) -> None:
        if self.__state not in (GamePlayState.RUNNING, GamePlayState.CHASING):
            return
        self.__previous_state = self.__state
        self.__maze_board.pause_time()

        self.__state = GamePlayState.CHEAT
        self.__cheat_overlay.mount()

    def __close_cheat(self) -> None:
        self.__cheat_overlay.unmount()
        self.__state = self.__previous_state
        self.__maze_board.start_time()

    def __submit_cheat(self) -> None:
        command = " ".join(self.__cheat_overlay.command.split()).lower()
        match command:
            case "/rm ghosts":
                for ghost in self.__moving_ghosts:
                    ghost.unmount()
                self.__moving_ghosts = ()
                self.__respawn_ghost_start_times.clear()
            case "/enable chasing":
                self.__permanent_chasing = True
                self.__previous_state = GamePlayState.CHASING
                self.__enter_chasing()
            case "/disable chasing":
                self.__permanent_chasing = False
                if not self.__super_pacgum_active():
                    self.__previous_state = GamePlayState.RUNNING
                    self.__enter_running()
            case "/pacgum multiplier":
                self.__pacgum_multiplier = 100
            case "/superpacgum multiplier":
                self.__super_pacgum_multiplier = 2
            case "/ghost multiplier":
                self.__ghost_multiplier = 100
            case "/all multiplier":
                self.__pacgum_multiplier = 2
                self.__super_pacgum_multiplier = 2
                self.__ghost_multiplier = 2
            case "/speed multiplier":
                self.__pacman.double_speed()
            case _:
                self.__cheat_overlay.show_error()
                return
        self.__close_cheat()

    def __on_escape(self) -> None:
        if self.__state == GamePlayState.CHEAT:
            self.__close_cheat()
        else:
            self.__return_to_menu()

    def __start_game_play(self) -> None:
        if self.__state == GamePlayState.CHEAT:
            self.__submit_cheat()
        elif self.__result_overlay is not None:
            self.__restart_after_score = self.__result_overlay.restart_selected
            self.__result_overlay.unmount()
            self.__result_overlay = None
            self.__show_name_entry()
        elif self.__state in (GamePlayState.START, GamePlayState.NEXT_LEVEL):
            if self.__state == GamePlayState.START:
                self.__start_overlay.unmount()
            else:
                self.__next_level_overlay.unmount()
            self.__maze_board.start_time()

            self.__state = GamePlayState.RUNNING

        elif self.__state in (GamePlayState.RUNNING, GamePlayState.CHASING):
            self.__maze_board.pause_time()
            self.__previous_state = self.__state
            self.__paused_overlay.mount()
            self.__state = GamePlayState.PAUSED

        elif self.__state == GamePlayState.PAUSED:
            self.__paused_overlay.unmount()
            self.__maze_board.start_time()
            self.__state = self.__previous_state
        elif self.__state == GamePlayState.INPUT:
            if not self.__save_player_high_score():
                return
            if self.__restart_after_score:
                self.unmount()
                self.__game_state_manager.reset_game()
                self.mount()
            else:
                self.__return_to_menu()

    def __return_to_menu(self) -> None:
        """Reset gameplay before handling control back to the menu."""
        self.unmount()
        self.__game_state_manager.reset_game()
        self.__game_state_manager.change_state(GameState.MENU)

    def __save_player_high_score(self) -> bool:
        """Reject blank names and keep existing scores first on ties."""
        player_name = self.__input_overlay.player_name.strip()
        if not player_name:
            return False

        top_scores = self.__game_state_manager.players_score[:10]
        new_score = PlayerScoreModel(
            name=player_name, points=self.__game_state_manager.score
        )
        rank = 1 + sum(
            score.points >= new_score.points for score in top_scores
        )
        if rank <= 10:
            top_scores.insert(rank - 1, new_score)
            top_scores = top_scores[:10]
            self.__game_state_manager.players_score[:] = top_scores
            self.__game_state_manager.save_high_scores_players()
            self.__input_overlay.update_message(f"NEW HIGH SCORE RANK {rank}")
        else:
            self.__input_overlay.update_message("NOT IN TOP 10 FOR NOW")
        return True

    def __bind_controls(self) -> None:
        """Bind menu controls, movement and text input once per scene."""
        bind = self._events_container.add_event
        bind(key=Key.ESC, callback=self.__on_escape)
        bind(key=Key.SLASH, callback=self.__open_cheat)
        bind(key=Key.ENTER, callback=self.__start_game_play)
        bind(key=Key.BACKSPACE, callback=self.__on_backspace_pressed)
        bind(key=Key.SPACE, callback=partial(self.__on_character_key, " "))

        for character in ascii_uppercase:
            bind(
                key=Key[character],
                callback=partial(self.__on_character_key, character),
            )
        # EventContainer dispatches by the integer value of each key.
        for digit in DigitKey:
            bind(
                key=cast(Key, digit),
                callback=partial(self.__on_character_key, chr(digit.value)),
            )
        for direction in Direction:
            bind(
                key=Key[direction.name],
                callback=partial(self.__on_arrow_key, direction),
            )

    def __on_arrow_key(self, direction: Direction) -> None:
        if self.__result_overlay is not None:
            if direction in (Direction.UP, Direction.DOWN):
                self.__result_overlay.change_active_button()
        elif self.__state in (GamePlayState.RUNNING, GamePlayState.CHASING):
            self.__pacman.change_direction(direction)

    def __on_character_key(self, character: str) -> None:
        if self.__state == GamePlayState.CHEAT:
            self.__cheat_overlay.add_character(character)
            return
        if self.__state == GamePlayState.INPUT:
            self.__input_overlay.add_name_character(character)
            return

        if self.__state in (GamePlayState.RUNNING, GamePlayState.CHASING):
            pacman_directions = {
                "W": Direction.UP,
                "A": Direction.LEFT,
                "S": Direction.DOWN,
                "D": Direction.RIGHT,
            }
            direction = pacman_directions.get(character)
            if direction is not None:
                self.__pacman.change_direction(direction)

    def __on_backspace_pressed(self) -> None:
        if self.__state == GamePlayState.CHEAT:
            self.__cheat_overlay.backspace()
            return
        if self.__state == GamePlayState.INPUT:
            self.__input_overlay.remove_last_name_character()
