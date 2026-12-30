from typing import cast
from src.mazegenerator import MazeGenerator
from src.core import PixelImage, Engine, ImageType, GridImage, RgbColors, FrameImage
import math
from src.pacman.scenes.common import Maze, Cell


TOTAL_COLS = 15
TOTAL_ROWS = 15

class MazeGame:
    def __init__(
        self,
        engine: Engine,
        parent: PixelImage,
        maze_generator: MazeGenerator
    ) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent
        self.__maze_generator: MazeGenerator = maze_generator


        self.__maze_container: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=.75,
            height=.75,
            position=(.5, .5),
        ).set_parent(self.__parent).to_center().create()

        self.__maze: Maze = Maze(
            engine=self.__engine,
            maze_generator=self.__maze_generator,
            parent=self.__maze_container,
            total_cols=TOTAL_COLS, 
            total_rows=TOTAL_ROWS
        )

    def mount(self) -> None:
        self.__maze_container.mount()
        self.__maze.mount()

    def unmount(self) -> None:
        self.__maze_container.unmount()
        self.__maze.unmount()

    @property
    def maze(self) -> Maze:
        return self.__maze

    def draw(self) -> None:
        self.__maze.draw()

    @property
    def total_rows(self) -> int:
        return TOTAL_ROWS

    @property
    def total_cols(self) -> int:
        return TOTAL_COLS

    def __getitem__(self, index: int) -> list[Cell]:
        return self.__maze.cells[index]

    @property
    def maze_img(self) -> PixelImage:
        return self.__maze.maze

    @property
    def cell_content_size(self) -> int:
        return self.__maze.cell_content_size

    @property
    def cell_size(self) -> int:
        return self.__maze.cell_size

    @property
    def cell_border_size(self) -> int:
        return self.__maze.cell_border_size

    @property
    def cells_42(self) -> list[tuple[int, int]]:
        return self.__maze.cells_42

    @property
    def maze_background(self) -> PixelImage:
        return self.__maze.maze_background

    @property
    def maze_wrapper(self) -> GridImage:
        return self.__maze.maze_wrapper

