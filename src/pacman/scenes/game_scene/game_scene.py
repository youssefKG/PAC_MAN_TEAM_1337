import time
from typing import override 
from src.pacman.scenes.base import BaseScene
from src.core import (
    Engine,
    PixelImage,
    RgbColors,
    ImageType,
    PngImage,
    Key
)
from src.pacman.game_state import GameState, GameStateManager, HIGH_SCORES_PATH
from src.pacman.validation_models import PlayerScoreModel, PlayerScoreRootModel
from src.pacman.config_parser import Config
from src.mazegenerator import MazeGenerator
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
    Timer
)

from .maze_game import MazeGame, TOTAL_ROWS, TOTAL_COLS
from .game_play_state import GamePlayState
from .start_overlay import StartOverlay
from .paused_overlay import PausedOverlay
from .defeat_overlay import DefeatOverlay
from .victory_overlay import VictoryOverlay
from .input_overlay import InputOverlay
from .cheat_overlay import CheatOverlay
from src.pacman.scenes.common.entities import GhostState
from src.pacman.scenes.common.entities import PacmanState


SUPER_PACGUMS_ROWS_COLS: list[tuple[int, int]] = [
    (0, 0),
    (TOTAL_COLS - 1, 0),
    (0, TOTAL_ROWS - 1),
    (TOTAL_COLS - 1, TOTAL_ROWS - 1)
]


class GameScene(BaseScene):

    CHASING_PER_SECOND: float = 5.
    RESPAWN_PER_SECOND: float = 3.

    def __init__(self, engine: Engine, game_state_manager: GameStateManager, config: Config) -> None:
        super().__init__(engine=engine)
        self.__config: Config = config
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__scene_container: PixelImage = self.__new_scene_container()

        self.__maze_generator: MazeGenerator = MazeGenerator(size=(TOTAL_COLS, TOTAL_ROWS))
        self.__maze_game: MazeGame = MazeGame(
            engine=self._engine,
            parent=self.__scene_container,
            maze_generator=self.__maze_generator
        )
        self.__maze_board: MazeBoard = self.__new_maze_board()
        self.__is_maze_generated: bool = False
        self.__state: GamePlayState = GamePlayState.START

        self.__pacgum_factory: PacgumFactory = PacgumFactory(
            engine=self._engine,
            parent=self.__maze_game.maze_img
        )

        self.__super_pacgums_col_row: list[tuple[int, int]]= list()
        self.__super_pacgums: list[SuperPacgum] = self.__new_super_pacgums()
        self.__pacgums: list[Pacgum | None] = self.__new_pacgums()
        self.__score: int = 0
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

        self.__timer: Timer = Timer(engine=engine, parent=self.__maze_game.maze_img)
        self.__start_overlay: StartOverlay = StartOverlay(engine=self._engine, parent=self.__scene_container)
        self.__paused_overlay: PausedOverlay = PausedOverlay(engine=self._engine, parent=self.__maze_game.maze_img)
        self.__defeat_overlay: DefeatOverlay = DefeatOverlay(engine=self._engine, parent=self.__maze_game.maze_img)
        self.__victory_overlay: VictoryOverlay = VictoryOverlay(engine=self._engine, parent=self.__maze_game.maze_img)
        self.__input_overlay: InputOverlay = InputOverlay(engine=self._engine, parent=self.__maze_game.maze_img)

        self.__cheat_overlay = CheatOverlay(engine=engine, parent=self.__scene_container)
        self.__cheat_command = ""
        self.__permanent_chasing = False
        self.__previous_state = GamePlayState.RUNNING
        self.__cheat_started_at = 0.

        self.__blink_started_at: float | None = None
        self.__has_submitted_high_score: bool = False
        self.__is_game_over_waiting_for_enter: bool = False
        self.__eaten_super_pacgum_start_time: float | None = None
        self.__start_time: float | None = None
        self.__current_time: float = .0

        self.__start_overlay_start_time = None
        self.__is_updated_start_text: bool = True

    
        self.__respawn_remaining: float | None = None
        self.__running_start_time: float | None = None
        self.__respawn_ghost_start_times: dict[Blinky | Pinky | Inky | Clyde, float] = {}
        self.__respawn_inky_start_time: float | None = None


    def __new_super_pacgums(self) -> list[SuperPacgum]:
        super_pacgums: list[SuperPacgum] = list()
        for col, row in SUPER_PACGUMS_ROWS_COLS:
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
        for row in range(TOTAL_ROWS):
            for col in range(TOTAL_COLS):
                if (
                    (col, row) not in self.__maze_game.cells_42
                    and (col, row) not in SUPER_PACGUMS_ROWS_COLS
                ):
                    gum: Pacgum = self.__pacgum_factory.create(
                        pacgum_type=PacgumType.REGULAR,
                        position=self.__col_row_to_x_y_on_maze(col, row),
                        size=self.__maze_game.cell_content_size,
                        z_index=1
                    )
                    pacgums.append(gum)
                else:
                    pacgums.append(None)
        return pacgums

    def __new_maze_board(self) -> MazeBoard:
        maze_board: MazeBoard = MazeBoard(
            engine=self._engine,
            maze=self.__maze_game.maze,
            state=MazeBoardState(
                total_time=100,
                total_score=1000,
                total_hearts=5
            )
        )
        maze_board.pause_time()
        return maze_board


    @override
    def mount(self) -> None:
        super().mount()
        self.__scene_container.mount()
        self.__maze_game.mount()
        self.__maze_board.mount()
        self.__maze_board.update_points(self.__score)
        self.__show_super_pacgums()
        self.__show_pacgums()
        self.__pacman.mount()
        for ghost in self.__moving_ghosts:
            ghost.mount()
        if self.__state == GamePlayState.START:
            self.__start_overlay.mount()
        if not self.__is_maze_generated:
            self.__set_events_to_events_container()
            self.__is_maze_generated = True
            self.__maze_generator.generate()
            self.__maze_game.draw()

    @override
    def unmount(self) -> None:
        super().unmount()
        self.__start_overlay.unmount()
        self.__paused_overlay.unmount()
        if self.__respawn_remaining is not None and self.__respawn_remaining > 0:
            self.__timer.unmount()
        self.__respawn_remaining = None
        self.__victory_overlay.unmount()
        self.__defeat_overlay.unmount()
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

    @override
    def update(self) -> None:
        if self.__start_time is None:
            self.__start_time = time.time()
        match self.__state:
            case GamePlayState.CHEAT:
                return
            case GamePlayState.START:
                self.__update_in_start_state()
            case GamePlayState.RUNNING:
                
                self.__update_in_running_state()
            case GamePlayState.CHASING:
                if not self.__permanent_chasing and not self.__super_pacgum_active():
                    self.__enter_running()
                self.__update_in_running_state()
            case GamePlayState.PACMAN_RESPAWN:
                self.__update_in_pacman_respawn_state()
            case GamePlayState.PAUSED:
                self.__update_in_paused_state() 
            case GamePlayState.VICTORY:
                self.__update_in_victory_state()
            case GamePlayState.DEFEAT:
                self.__update_in_defeat_state()
            case GamePlayState.INPUT:
                self.__update_in_input_state()
            case _:
                ...

    def __update_in_pacman_respawn_state(self) -> None:
        if self.__respawn_remaining is None:
            self.__timer.mount()
            self.__respawn_remaining = self.RESPAWN_PER_SECOND
            self.__config.player.lives -= 1

            for ghost in self.__moving_ghosts:
                if ghost not in self.__respawn_ghost_start_times:
                    ghost.change_state(GhostState.RANDOM)
            self.__pacman.update()
        elif self.__respawn_remaining > 0:
            self.__respawn_remaining -= self._engine.delta_time
            if self.__respawn_remaining <= 1e-9:
                self.__respawn_remaining = 0.
                self.__timer.unmount()

        for ghost in self.__moving_ghosts:
            ghost.update()

        if self.__respawn_remaining == 0 and all(
            not self.__pacman.is_collide(ghost)
            for ghost in self.__moving_ghosts
            if ghost not in self.__respawn_ghost_start_times
        ):
            self.__respawn_remaining = None
            self.__running_start_time = None
            self.__state = GamePlayState.RUNNING
            self.__pacman.change_state(PacmanState.NORMAL)
            for ghost in self.__moving_ghosts:
                if ghost not in self.__respawn_ghost_start_times:
                    ghost.change_state(GhostState.NORMAL)

    def __update_in_start_state(self) -> None:
        if self.__start_overlay_start_time is None:
            self.__start_overlay_start_time = time.time()

        is_odd_time = (time.time() - self.__start_overlay_start_time) % 2

        if is_odd_time <= 1. and not self.__is_updated_start_text:
            self.__start_overlay.update_text("START")
            self.__is_updated_start_text = True

        elif is_odd_time > 1 and self.__is_updated_start_text:
            self.__start_overlay.update_text("")
            self.__is_updated_start_text = False

    def __super_pacgum_active(self) -> bool:
        start = self.__eaten_super_pacgum_start_time
        return start is not None and time.time() < start + self.CHASING_PER_SECOND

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
        for idx, super_gum in enumerate(self.__super_pacgums.copy()):
            if super_gum is not None and self.__pacman.is_collide(super_gum):
                super_gum.delete()
                self.__add_points(self.__config.score.points_per_super_pacgum * self.__super_pacgum_multiplier)
                self.__eaten_super_pacgum_start_time = time.time()
                self.__enter_chasing()
                del self.__super_pacgums[idx]

    def __check_pacman_collision_with_ghosts(self) -> None:
        collided_ghosts = [
            ghost for ghost in self.__moving_ghosts
            if ghost not in self.__respawn_ghost_start_times and self.__pacman.is_collide(ghost)
        ]
        if collided_ghosts:
            if self.__state == GamePlayState.RUNNING:
                self.__state = GamePlayState.PACMAN_RESPAWN
                self.__pacman.change_state(PacmanState.RESPAWN)
                for ghost in self.__moving_ghosts:
                    if ghost not in self.__respawn_ghost_start_times:
                        ghost.change_state(GhostState.PACMAN_RESPAWN)
                self.__maze_board.pop_heart()
            elif self.__state == GamePlayState.CHASING:
                for ghost in collided_ghosts:
                    self.__add_points(self.__config.score.points_per_ghost * self.__ghost_multiplier)
                    ghost.change_state(GhostState.RESPAWN)
                    _ = self.__respawn_ghost_start_times.setdefault(ghost, time.time())

            elif self.__state == GamePlayState.PACMAN_RESPAWN:
                for ghost in collided_ghosts:
                    ghost.change_state(GhostState.RANDOM)
            
            elif self.__state == GamePlayState.PACMAN_RESPAWN:
                for ghost in self.__moving_ghosts:
                    if ghost not in self.__respawn_ghost_start_times:
                        self.__blinky.change_state(GhostState.RANDOM)
                
    def __update_in_running_state(self) -> None:
        if self.__running_start_time is None:
            self.__running_start_time = time.time()

        for ghost, respawn_start_time in tuple(self.__respawn_ghost_start_times.items()):
            if time.time() >= respawn_start_time + self.RESPAWN_PER_SECOND:
                ghost.change_state(
                    GhostState.FRIGHTENED
                    if self.__state == GamePlayState.CHASING
                    else GhostState.NORMAL
                )
                del self.__respawn_ghost_start_times[ghost]
     
        self.__check_pacman_collision_with_pacgums()
        self.__check_pacman_collision_with_super_pacgum()
        self.__check_pacman_collision_with_ghosts()
        if all(pacgum is None for pacgum in self.__pacgums) and all(super_pacgum is None for super_pacgum in self.__super_pacgums):
            if self.__is_score_in_top_ten():
                self.__state = GamePlayState.VICTORY
                self.__victory_overlay.mount()
            else:
                self.__state = GamePlayState.DEFEAT
                self.__defeat_overlay.mount()
            return

        if self.__config.player.lives == 0:
            self.__state = GamePlayState.DEFEAT
            self.__defeat_overlay.mount()

        for ghost in self.__moving_ghosts:
            ghost.update()
        self.__pacman.update()

    def __update_in_paused_state(self) -> None:
        if self.__start_time:
            is_odd_time = (time.time() - self.__start_time) % 2
        else:
            is_odd_time = (0) % 2
            ...

        if int(is_odd_time) < 1. and not self.__paused_overlay.is_updated_text:
            self.__paused_overlay.update_text("Press enter to continue...")
            self.__paused_overlay.is_updated_text = True
        
        elif int(is_odd_time) >= 1. and self.__paused_overlay.is_updated_text:
            self.__paused_overlay.update_text()
            self.__paused_overlay.is_updated_text = False

    def __update_in_victory_state(self) -> None:
        self.__maze_board.pause_time()
        self.__victory_overlay.update()
        if self.__victory_overlay.is_blinking:
            if self.__blink_started_at is None:
                self.__blink_started_at = time.perf_counter()
            elif time.perf_counter() - self.__blink_started_at >= 3.0:
                self.__victory_overlay.unmount()
                self.__input_overlay.mount()
                self.__blink_started_at = None
                self.__state = GamePlayState.INPUT

    def __update_in_defeat_state(self) -> None:
        self.__maze_board.pause_time()
        self.__defeat_overlay.update()
        if self.__defeat_overlay.is_blinking and not self.__is_game_over_waiting_for_enter:
            if self.__blink_started_at is None:
                self.__blink_started_at = time.perf_counter()
            elif time.perf_counter() - self.__blink_started_at >= 3.0:
                self.__defeat_overlay.show_continue_prompt()
                self.__blink_started_at = None
                self.__is_game_over_waiting_for_enter = True

    def __update_in_input_state(self) -> None:
        self.__maze_board.pause_time()
        self.__input_overlay.update()

    def __check_pacman_collision_with_pacgums(self) -> None:
        pacman_x, pacman_y = self.__pacman.position_on_maze()
        pacman_col, pacman_row = self.__maze_game.maze.x_y_to_col_row(x=pacman_x, y=pacman_y)
        pacgum_idx: int = pacman_row * self.__maze_game.total_rows + pacman_col
        pacgum: Pacgum | None = self.__pacgums[pacgum_idx]
        if pacgum is not None and self.__pacman.is_collide(pacgum):
            pacgum.delete()
            self.__pacgums[pacgum_idx] = None
            self.__add_points(self.__config.score.points_per_pacgum * self.__pacgum_multiplier)

    def __add_points(self, points: int) -> None:
        self.__score += points
        self.__maze_board.update_points(self.__score)

    @override
    def render(self) -> None:
        self.__maze_board.render()
        self.__pacman.render()

        for super_pacgum in self.__super_pacgums:
            if super_pacgum:
                super_pacgum.render()

        for ghost in self.__moving_ghosts:
            ghost.render()
        if self.__respawn_remaining is not None and self.__respawn_remaining > 0:
            self.__timer.render()

    def __new_scene_container(self) -> PixelImage:
        window_width, window_height = self._engine.window_dimension
        return self._engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=window_width,
            height=window_height,
            position=(0, 0),
        ).set_parent().create()

    def __col_row_to_x_y_on_maze(self, col: int, row: int) -> tuple[int, int]:
        return (
            self.__maze_game[row][col].x + self.__maze_game.cell_border_size,
            self.__maze_game[row][col].y + self.__maze_game.cell_border_size
        )

    def __new_pacman(self) -> Pacman:
        return Pacman(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(2, 0),
            size=int(self.__maze_game.cell_content_size),
            maze=self.__maze_game.maze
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
                self.__maze_game.maze.total_cols - 1, self.__maze_game.maze.total_rows - 1
            ),
            size=self.__maze_game.cell_content_size,
            maze=self.__maze_game.maze,
            pacman=self.__pacman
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
            pacman=self.__pacman
        )

    def __open_cheat(self) -> None:
        if self.__state not in (GamePlayState.RUNNING, GamePlayState.CHASING):
            return
        self.__previous_state = self.__state
        self.__cheat_started_at = time.time()
        self.__state = GamePlayState.CHEAT
        self.__cheat_overlay.mount()

    def __close_cheat(self) -> None:

        elapsed = time.time() - self.__cheat_started_at
        if self.__eaten_super_pacgum_start_time is not None:
            self.__eaten_super_pacgum_start_time += elapsed
        for ghost in self.__respawn_ghost_start_times:
            self.__respawn_ghost_start_times[ghost] += elapsed
        for ghost in self.__moving_ghosts:
            if ghost not in self.__respawn_ghost_start_times:
                self.__respawn_ghost_start_time = None

        self.__cheat_overlay.unmount()
        self.__state = self.__previous_state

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
                self.__close_cheat()
                self.__enter_chasing()
                return
            case "/disable chasing":
                self.__permanent_chasing = False
                self.__close_cheat()
                if not self.__super_pacgum_active():
                    self.__enter_running()
                return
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
        self.__cheat_command = command
        self.__close_cheat()

    def __on_key_pressed(self, pressed_key: Key) -> None:
        match pressed_key:
            case Key.ESC:
                if self.__state == GamePlayState.CHEAT:
                    self.__close_cheat()
                else:
                    self.__return_to_menu()
            case _:
                pass

    def __start_game_play(self) -> None:
        if self.__state == GamePlayState.CHEAT:
            self.__submit_cheat()
        elif self.__state == GamePlayState.DEFEAT and self.__is_game_over_waiting_for_enter:
            self.__return_to_menu()
        elif self.__state == GamePlayState.START:
            self.__start_overlay.unmount()

            self.__state = GamePlayState.RUNNING
            self.__start_time = time.time()

        elif self.__state in (GamePlayState.RUNNING, GamePlayState.CHASING):
            self.__curent_time = time.time() - self.__start_time
            self.__previous_state = self.__state
            self.__paused_overlay.mount()
       
            self.__state = GamePlayState.PAUSED

        elif self.__state == GamePlayState.PAUSED:
            self.__paused_overlay.unmount()
            self.__state = self.__previous_state
        elif self.__state == GamePlayState.INPUT:
            if not self.__save_player_high_score():
                return
            self.__return_to_menu()

    def __return_to_menu(self) -> None:
        """Reset gameplay before handing control back to the menu."""
        self.unmount()
        engine = self._engine
        game_state_manager = self.__game_state_manager
        config = self.__config
        self.__init__(engine, game_state_manager, config)
        self.__game_state_manager.change_state(GameState.MENU)

    def __save_player_high_score(self) -> bool:
        if self.__has_submitted_high_score:
            return False
        player_name = self.__input_overlay.player_name.strip()
        if not player_name:
            return False

        with open(HIGH_SCORES_PATH, "r", encoding="UTF-8") as high_scores_file:
            high_scores = PlayerScoreRootModel.model_validate_json(
                high_scores_file.read()
            ).root

        high_scores.sort(key=lambda player_score: player_score.points, reverse=True)
        top_scores = high_scores[:10]
        new_score = PlayerScoreModel(name=player_name, points=self.__score)
        rank = 1 + sum(score.points >= new_score.points for score in top_scores)
        if len(top_scores) < 10 or rank <= 10:
            top_scores.insert(rank - 1, new_score)
            top_scores = top_scores[:10]
            self.__game_state_manager.players_score[:] = top_scores
            self.__game_state_manager.save_high_scores_players()
            self.__input_overlay.update_message(f"NEW HIGH SCORE RANK {rank}")
        else:
            self.__input_overlay.update_message("NOT IN TOP 10 FOR NOW")
        self.__has_submitted_high_score = True
        return self.__has_submitted_high_score

    def __is_score_in_top_ten(self) -> bool:
        with open(HIGH_SCORES_PATH, "r", encoding="UTF-8") as high_scores_file:
            high_scores = PlayerScoreRootModel.model_validate_json(
                high_scores_file.read()
            ).root

        top_scores = sorted(
            high_scores,
            key=lambda player_score: player_score.points,
            reverse=True
        )[:10]
        if len(top_scores) < 10:
            return True
        rank = 1 + sum(score.points >= self.__score for score in top_scores)
        return rank <= 10


    def __set_events_to_events_container(self) -> None:
        self._events_container.add_event(key=Key.ESC, callback=lambda: self.__on_key_pressed(Key.ESC))
        self._events_container.add_event(key=Key.SLASH, callback=self.__open_cheat)
        alphabetic_keys = (
            (Key.A, "A"), (Key.B, "B"), (Key.C, "C"), (Key.D, "D"),
            (Key.E, "E"), (Key.F, "F"), (Key.G, "G"), (Key.H, "H"),
            (Key.I, "I"), (Key.J, "J"), (Key.K, "K"), (Key.L, "L"),
            (Key.M, "M"), (Key.N, "N"), (Key.O, "O"), (Key.P, "P"),
            (Key.Q, "Q"), (Key.R, "R"), (Key.S, "S"), (Key.T, "T"),
            (Key.U, "U"), (Key.V, "V"), (Key.W, "W"), (Key.X, "X"),
            (Key.Y, "Y"), (Key.Z, "Z")
        )
        for key, character in alphabetic_keys:
            self._events_container.add_event(
                key=key,
                callback=lambda value=character: self.__on_character_key(value)
            )
        self._events_container.add_event(
            key=Key.SPACE,
            callback=lambda: self.__on_character_key(" ")
        )
        self._events_container.add_event(
            key=Key.BACKSPACE,
            callback=self.__on_backspace_pressed
        )

        self._events_container.add_event(key=Key.UP, callback=lambda: self.__on_arrow_key(Direction.UP))
        self._events_container.add_event(key=Key.LEFT, callback=lambda: self.__on_arrow_key(Direction.LEFT))
        self._events_container.add_event(key=Key.DOWN, callback=lambda: self.__on_arrow_key(Direction.DOWN))
        self._events_container.add_event(key=Key.RIGHT, callback=lambda: self.__on_arrow_key(Direction.RIGHT))
        self._events_container.add_event(key=Key.ENTER, callback=lambda: self.__start_game_play())

    def __on_arrow_key(self, direction: Direction) -> None:
        if self.__state != GamePlayState.CHEAT:
            self.__pacman.change_direction(direction)

    def __on_character_key(self, character: str) -> None:
        if self.__state == GamePlayState.CHEAT:
            self.__cheat_overlay.add_character(character)
            return
        if self.__state == GamePlayState.INPUT:
            if self.__has_submitted_high_score:
                return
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
        elif character == "J":
            self._engine.close_window()

    def __on_backspace_pressed(self) -> None:
        if self.__state == GamePlayState.CHEAT:
            self.__cheat_overlay.backspace()
            return
        if self.__state == GamePlayState.INPUT and not self.__has_submitted_high_score:
            self.__input_overlay.remove_last_name_character()


