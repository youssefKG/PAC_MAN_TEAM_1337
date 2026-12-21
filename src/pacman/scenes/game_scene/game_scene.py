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
from src.pacman.game_state import GameState, GameStateManager
from src.pacman.config_parser import Config
from src.mazegenerator import MazeGenerator
from src.pacman.scenes.common import MazeBoard, MazeBoardState, Pacgum, Pacman, Pinky, Blinky, Direction, Clyde, Inky
from .maze_game import MazeGame, TOTAL_ROWS, TOTAL_COLS
# from .timer import Timer
from .game_play_state import GamePlayState
from .start_panel import StartPanel
from .pause_panel import PausePanel


class GameScene(BaseScene):
    def __init__(self, engine: Engine, game_state_manager: GameStateManager, config: Config) -> None:
        super().__init__(engine=engine)
        self.__config: Config = config
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__scene_container: PixelImage = self.__new_scene_container()

        #MazeBoard
        self.__maze_generator: MazeGenerator = MazeGenerator(size=(TOTAL_COLS, TOTAL_ROWS))
        self.__maze_game: MazeGame = MazeGame(
            engine=self._engine,
            parent=self.__scene_container,
            maze_generator=self.__maze_generator
        )
        self.__state = GamePlayState.START
        self.__maze_board: MazeBoard = self.__new_maze_board()

        self.__pacgums: list[Pacgum | None] = self.__new_gums()
        
        self.__pacman: Pacman = self.__new_pacman()
        self.__blinky: Blinky = self.__new_blinky()
        self.__pinky: Pinky = self.__new_pinky()
        self.__clyde: Clyde = self.__new_clyde()
        self.__inky: Inky = self.__new_inky()

        # self.__timer: Timer = Timer(
        #     engine=self._engine,
        #     parent=self.__scene_container
        # )
        #---------------- start panel --------------------------------------- 
        self.__start_panel = StartPanel(engine=self._engine, parent=self.__scene_container)
        #----------------- pause game -----------------------
        self.__pause_panel = PausePanel(engine=self._engine, parent=self.__maze_game.maze_img)

        self.__start_time: float = .0
        self.__current_time: float = .0 

        self.__set_events_to_events_container()

    def __new_gums(self) -> list[Pacgum | None]:
        pac_gums: list[Pacgum | None] = list()
        for row in range(TOTAL_ROWS):
            for col in range(TOTAL_COLS):
                gum: Pacgum | None = Pacgum(
                    engine=self._engine,
                    parent=self.__maze_game.maze_img,
                    position=self.__col_row_to_x_y_on_maze(row, col),
                    size=int(self.__maze_game.cell_content_size),
                    is_visible=True
                ) if (row, col) not in self.__maze_game.cells_42  else None
                pac_gums.append(gum)
        return pac_gums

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
        self.__maze_game.draw()
        self.__scene_container.mount()

    @override
    def unmount(self) -> None:
        super().unmount()
        self.__scene_container.unmount()

    @override
    def update(self) -> None:
        match self.__state:
            case GamePlayState.START:
               self.__update_in_start_state()
            case GamePlayState.PLAY:
                self.__update_in_play_state()
            case GamePlayState.PAUSE:
                self.__update_in_pause_state() 
            case GamePlayState.WIN:
                self.__update_in_win_state()
            case GamePlayState.LOSE:
                self.__update_in_lose_state()

        self.__maze_board.update()
        #
        # self.__pacman.update()
        # self.__blinky.update()
        # self.__pinky.update()
        # self.__clyde.update()
        # self.__inky.update()

    def __update_in_start_state(self) -> None:
        self.__maze_board.update()
        is_odd_time = int((time.time() - self.__start_time) % 2)

        if is_odd_time and not self.__start_panel.is_updated_text:
            self.__start_panel.update_text("START")
            self.__is_updated_text = True

        elif not is_odd_time and self.__start_panel.is_updated_text:
            self.__start_panel.update_text("")
            self.__is_updated_text = False

    def __update_in_play_state(self) -> None:
        self.__check_pacman_collision_with_pacgums()
        if all(pacgum is None for pacgum in self.__pacgums):
            self.__state = GamePlayState.PAUSE
            return
        if self.__config.player.lives == 0:
            self.__state = GamePlayState.LOSE

        self.__maze_board.update()
        self.__pacman.update()
        self.__blinky.update()
        self.__pinky.update()
        self.__inky.update()
        self.__clyde.update()

    def __update_in_pause_state(self) -> None:
        self.__maze_board.update()
        is_odd_time = (time.time() - self.__start_time) % 3

        if int(is_odd_time) < 2 and not self.__pause_panel.is_updated_text:
            self.__pause_panel.update_text("Press enter to continue...")
            self.__pause_panel.is_updated_text = True
        
        elif 2 <= int(is_odd_time) < 2.3 and self.__pause_panel.is_updated_text:
            self.__pause_panel.update_text()
            self.__pause_panel.is_updated_text = False

    def __update_in_win_state(self) -> None:
        self.__maze_board.update()

    def __update_in_lose_state(self) -> None:
        pass

    def __check_pacman_collision_with_pacgums(self) -> None:
        pacman_x, pacman_y = self.__pacman.position_on_maze()
        pacman_col, pacman_row = self.__maze_game.maze.x_y_to_col_row(x=pacman_x, y=pacman_y)
        pacgum_idx: int = pacman_row * self.__maze_game.total_rows + pacman_col
        pacgum: Pacgum | None = self.__pacgums[pacgum_idx]
        if pacgum is not None and self.__pacman.is_collide(pacgum):
            # self.__state.eaten_gums_counter += 1
            # self.__state.score += self.__state.score_per_pacgum
            # self.__maze_board.update_score(self.__state.score)
            pacgum.delete()
            self.__pacgums[pacgum_idx] = None

    @override
    def render(self) -> None:
        self.__maze_board.render()
        self.__pacman.render()
        self.__blinky.render()
        self.__pinky.render()
        self.__clyde.render()
        self.__inky.render()


    def __new_scene_container(self) -> PixelImage:
        window_width, window_height = self._engine.window_dimension
        return self._engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=window_width,
            height=window_height,
            position=(0, 0),
        ).set_parent().create()

    def __col_row_to_x_y_on_maze(self, row: int, col: int) -> tuple[int, int]:
        return (
            self.__maze_game[row][col].x + self.__maze_game.cell_border_size,
            self.__maze_game[row][col].y + self.__maze_game.cell_border_size
        )

    def __new_pacman(self) -> Pacman:
        return Pacman(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(0, 2),
            size=int(self.__maze_game.cell_content_size),
            maze=self.__maze_game.maze
        )

    def __new_pinky(self) -> Pinky:
        return Pinky(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(
                0, self.__maze_game.maze.total_rows - 1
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
                self.__maze_game.maze.total_rows - 1, self.__maze_game.maze.total_cols - 1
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
                self.__maze_game.maze.total_cols - 1, 0
            ),
            size=self.__maze_game.cell_content_size,
            maze=self.__maze_game.maze,
            pacman=self.__pacman
        )

    def __on_key_pressed(self, pressed_key: Key) -> None:
        match pressed_key:
            case Key.ESC:
                self.unmount()
                self.__game_state_manager.change_state(GameState.MENU)
            case _:
                pass

    def __start_game_play(self) -> None:
        if self.__state == GamePlayState.START:
            self.__start_panel.hide()
            self.__pause_panel.hide()

            self.__state = GamePlayState.PLAY
            self.__start_time = time.time()

        elif self.__state == GamePlayState.PLAY:
            self.__curent_time = time.time() - self.__start_time
            self.__pause_panel.display()
       
            self.__state = GamePlayState.PAUSE

        elif self.__state == GamePlayState.PAUSE:
            self.__pause_panel.hide()
            self.__state = GamePlayState.PLAY


    def __set_events_to_events_container(self) -> None:
        self._events_container.add_event(key=Key.ESC, callback=lambda: self.__on_key_pressed(Key.ESC))
        self._events_container.add_event(key=Key.J, callback=lambda: self._engine.close_window())

        # **************************** PACMAN MOVEMENT START ******************************************
        self._events_container.add_event(key=Key.W, callback=lambda: self.__pacman.change_direction(Direction.UP))
        self._events_container.add_event(key=Key.A, callback=lambda: self.__pacman.change_direction(Direction.LEFT))
        self._events_container.add_event(key=Key.S, callback=lambda: self.__pacman.change_direction(Direction.DOWN))
        self._events_container.add_event(key=Key.D, callback=lambda: self.__pacman.change_direction(Direction.RIGHT))
        self._events_container.add_event(key=Key.UP, callback=lambda: self.__pacman.change_direction(Direction.UP))
        self._events_container.add_event(key=Key.LEFT, callback=lambda: self.__pacman.change_direction(Direction.LEFT))
        self._events_container.add_event(key=Key.DOWN, callback=lambda: self.__pacman.change_direction(Direction.DOWN))
        self._events_container.add_event(key=Key.RIGHT, callback=lambda: self.__pacman.change_direction(Direction.RIGHT))
        self._events_container.add_event(key=Key.ENTER, callback=lambda: self.__start_game_play())
        # **************************** PACMAN MOVEMENT END ******************************************


