from typing import override 
from src.pacman.scenes.base import BaseScene
from src.core import (
    Engine,
    PixelImage,
    ImageType,
    Key
)
from src.pacman.game_state import GameState, GameStateManager

from src.mazegenerator import MazeGenerator
from src.pacman.scenes.common import MazeBoard, MazeBoardState, Pacgum, Pacman, Blinky, Direction
from .maze_game import MazeGame, TOTAL_ROWS, TOTAL_COLS
# from .timer import Timer
from .game_play_state import GamePlayState


class GameScene(BaseScene):
    def __init__(self, engine: Engine, game_state_manager: GameStateManager) -> None:
        super().__init__(engine=engine)
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__scene_container: PixelImage = self.__new_scene_container()

        #MazeBoard
        self.__maze_generator: MazeGenerator = MazeGenerator(size=(TOTAL_COLS, TOTAL_ROWS))
        self.__maze_game: MazeGame = MazeGame(
            engine=self._engine,
            parent=self.__scene_container,
            maze_generator=self.__maze_generator
        )
        self.__maze_board: MazeBoard = self.__new_maze_board()
        self.__state = GamePlayState(True)
        self.__pacgums: list[Pacgum | None] = self.__new_gums()

        # self.__maze_board: MazeBoard = MazeBoard(
        #     engine=self._engine,
        #     maze=self.__maze_game.maze,
        #     state=MazeBoardState(
        #         total_time=100,
        #         total_score=1000,
        #         total_hearts=5
        #     )
        # )
        # self.__maze: Maze = self.__new_maze()

        # self.__maze_board = self.__new_maze_board()
        
        # self.__panel: GameContainerPanel = GameContainerPanel(
        #     engine=self._engine,
        #     parent=self.__scene_container
        # )
        #
       
        self.__pacman: Pacman = self.__new_pacman()
        self.__blinky: Blinky = self.__new_blinky()
        # self.__pinky: Pinky = self.__new_pinky()

        # self.__clyde: Clyde = self.__new_clyde()
        # self.__inky: Inky = self.__new_inky()
        #
        # self.__timer: Timer = Timer(
        #     engine=self._engine,
        #     parent=self.__scene_container
        # )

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
        # self.__panel.update(elapsed_time)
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
        self.__pacman.update()
        self.__blinky.update()
        # self.__pinky.update()


        # self.__clyde.update(elapsed_time)
        # self.__inky.update(elapsed_time)

    def __update_in_start_state(self) -> None:
        self.__maze_board.update()
        self.__pacman.update()

    def __update_in_play_state(self) -> None:
        pass

    def __update_in_pause_state(self) -> None:
        pass

    def __update_in_win_state(self) -> None:
        pass

    def __update_in_lose_state(self) -> None:
        pass

    @override
    def render(self) -> None:
        self.__maze_board.render()
        self.__pacman.render()
        self.__blinky.render()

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
            position=self.__col_row_to_x_y_on_maze(0, 0),
            size=int(self.__maze_game.cell_content_size),
            maze=self.__maze_game.maze
        )

    # def __new_pinky(self) -> Pinky:
    #     return Pinky(
    #         engine=self._engine,
    #         parent=self.__maze.maze,
    #         position=self.__get_position(1, 10),
    #         size=self.__maze.cell_content_size,
    #         maze=self.__maze,
    #         pacman_position=self.__pacman.position()
    #     )

    def __new_blinky(self) -> Blinky:
        return Blinky(
            engine=self._engine,
            parent=self.__maze_game.maze_img,
            position=self.__col_row_to_x_y_on_maze(1, 0),
            size=int(self.__maze_game.cell_content_size),
            maze=self.__maze_game.maze,
            pacman_position=self.__pacman.position(),
            # pacman_direction=self.__pacman.direction
        )

        # return Blinky(
        #     engine=self._engine,
        #     parent=self.__maze_game.maze_img,
        #     position=self.__get_position(0, 0),
        #     size=self.__maze.cell_content_size,
        #     maze=self.__maze,
        #     pacman_position=self.__pacman.position(),
        #     pacman_direction=self.__pacman.direction
        # )
    #
    #
    # def __new_clyde(self) -> Clyde:
    #     return Clyde(
    #         engine=self._engine,
    #         parent=self.__maze.maze,
    #         position=self.__get_position(3, 8),
    #         size=self.__maze.cell_content_size,
    #         maze=self.__maze,
    #         pacman_position=self.__pacman.position()
    #     )
    #
    # def __new_inky(self) -> Inky:
    #     return Inky(
    #         engine=self._engine,
    #         parent=self.__maze.maze,
    #         position=self.__get_position(3, 8),
    #         size=self.__maze.cell_content_size,
    #         maze=self.__maze,
    #         pacman_position=self.__pacman.position()
    #     )
    #
    def __get_position(self, row: int, col: int) -> tuple[int, int]:
        return (
            row * self.__maze.cell_size + self.__maze.cell_border_size,
            col * self.__maze.cell_size + self.__maze.cell_border_size
        )

    # def __move_pacman(self, pressed_key: Key) -> None:
    #     match pressed_key:
    #         case Key.LEFT:
    #             pass
    #         case _:
    #             pass
    #
    def __on_key_pressed(self, pressed_key: Key) -> None:
        match pressed_key:
            case Key.ESC:
                self.unmount()
                self.__game_state_manager.change_state(GameState.MENU)
            case _:
                pass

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
        # **************************** PACMAN MOVEMENT END ******************************************


