from typing import Annotated
from src.mazegenerator import MazeGenerator
from src.core import BaseImage, Engine, ImageType, GridImage, RgbColors, Vector2, PixelImage, Container
from .cell import Cell

class Maze:
    def __init__(
        self,
        engine: Engine,
        maze_generator: MazeGenerator,
        parent: BaseImage,
        total_rows: int,
        total_cols: int,
        size: float | int = .7,
        position:tuple[int | float, int | float] = (.5, .5)
    ) -> None:
        self.__maze_generator: MazeGenerator = maze_generator
        self.__parent: BaseImage = parent
        self.__engine: Engine = engine
        self.__total_rows: int = total_rows
        self.__total_cols: int =  total_cols
        self.__position: tuple[int | float, int | float] = position
        self.__maze_wrapper: GridImage = self.__new_maze_wrapper()
        self.__maze_background: PixelImage = self.__new_maze_background()
        self.__cell_size: int = self.__cell_dimension
        self.__cell_border_size: int = int(self.__cell_size * 0.1)
        self.__size: int | float = size
        self.__cell_content_size = self.__cell_size - (
            self.__cell_border_size * 2
        )
        self.__cell_size = self.__cell_border_size * 2 + self.__cell_content_size
        self.__cell_border_size = self.__cell_size - self.__cell_content_size  - self.__cell_border_size
        self.__maze: PixelImage = self.__new_maze()
        self.__cells_42: list[tuple[int, int]] = self._cells_42()
        self.__cells: list[list[Cell]] = self.__new_cells()

    def __new_maze_background(self) -> PixelImage:
        maze_background: PixelImage = self.__engine.new_image(
            width=.78,
            height=.79,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.498, .5)
        ).set_parent(self.__maze_wrapper).to_center().create()
        maze_background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return maze_background


    def __new_cells(self) -> list[list[Cell]]:
        cells: list[list[Cell]] = list()
        for row, hex_row in enumerate(self.__maze_generator.maze):
            cells_row: list[Cell] = list()
            for col,  hex_num in enumerate(hex_row):
                cell: Cell = Cell(
                    hex_num=hex_num, 
                    cell_size=self.__cell_size,
                    cell_border_size=self.__cell_border_size,
                    cell_content_size=self.__cell_content_size,
                    maze_img=self.__maze,
                    is_cell_42=(col, row) in self.__cells_42,
                    row=row,
                    col=col,
                    total_rows=self.__total_rows,
                    total_cols=self.__total_cols
              )
                cells_row.append(cell)
            cells.append(cells_row)
        return cells

    def __new_maze(self) -> PixelImage:
        width: int = (self.__cell_border_size * 2 + self.__cell_content_size) * self.__total_cols
        height: int = (self.__cell_border_size * 2 + self.__cell_content_size) * self.__total_rows
        maze: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=width,
            height=height,
            position=(.5, .5),
        ).set_parent(self.__maze_background).to_center().create()
        return maze

    def __new_maze_wrapper(self) -> GridImage:
        max_cells: int = max(self.__total_cols, self.__total_rows)
        size: int = min(self.__parent.height, self.__parent.width)
        cell_size: int = int(size * .8 / max_cells)
        width = cell_size * self.__total_cols
        height = cell_size * self.__total_rows
        return self.__engine.new_image(
            image_type=ImageType.GRID_IMAGE,
            width=width,
            height=height,
            total_cols=5,
            total_rows=4,
            col=0,
            row=2,
            path="src/assests/menu/green_menu.png",
            position=self.__position,
        ).set_parent(self.__parent).to_center().create()

    @property
    def __cell_dimension(self) -> int:
        min_size: int = min(self.__maze_background.width, self.__maze_background.height)
        max_cell: int = max(self.__total_rows, self.__total_rows)
        return int(min_size / max_cell)

    def draw(self) -> None:
        for cells_row in self.__cells:
            for cell in cells_row:
                cell.draw()

    def has_border(self, cell_hexa: int, direction: int) -> bool:
        return (cell_hexa & (1 << direction)) != 0


    @property
    def maze_hexa(self) -> list[list[int]]:
        return self.__maze_generator.maze

    @property
    def position(self) -> Vector2:
        return self.__maze.position

    @property
    def cells_42(self) -> list[tuple[int, int]]:
        return self.__cells_42

    def _cells_42(self) -> list[tuple[int, int]]:
        """Draw a “42” pattern in the maze for decoration."""
        if self.__total_rows < 10 or self.__total_cols < 14:
            return list()
        start_y = int(((self.__total_rows) / 2) - 3)
        start_x = int(((self.__total_cols) / 2) - 4)
        cells_42: list[tuple[int, int]] = list()

        for y in range(start_y, start_y + 3):
            cells_42.append((start_x, y))
        for x in range(start_x + 1, start_x + 3):
            cells_42.append((x, start_y + 2))
        for y in range(start_y + 3, start_y + 5):
            cells_42.append((start_x + 2, y))
        for x in range(start_x + 4, start_x + 7):
            cells_42.append((x, start_y))
        for y in range(start_y + 1, start_y + 3):
            cells_42.append((start_x + 6, y))
        for x in range(start_x + 4, start_x + 7):
            cells_42.append((x, start_y + 2))
        for y in range(start_y + 3, start_y + 5):
            cells_42.append((start_x + 4, y))
        for y in range(start_y + 3, start_y + 5):
            cells_42.append((start_x + 4, y))
        for x in range(start_x + 4, start_x + 7):
            cells_42.append((x, start_y + 4))
        return cells_42



    def mount(self) -> None:
        self.__maze_wrapper.mount()
        self.__maze_background.mount()
        self.__maze.mount()

    def unmount(self) -> None:
        self.__maze_wrapper.unmount()
        self.__maze_background.unmount()
        self.__maze.unmount()

    @property
    def cell_size(self) -> int:
        return self.__cell_border_size * 2 + self.__cell_content_size

    @property
    def cell_content_size(self) -> int:
        return self.__cell_content_size

    @property
    def maze(self) -> PixelImage:
        return self.__maze

    @property
    def cell_border_size(self) -> int:
        return self.__cell_border_size

    @property
    def cells(self) -> list[list[Cell]]:
        return self.__cells

    @property
    def total_rows(self) -> int:
        return self.__total_rows

    @property
    def total_cols(self) -> int:
        return self.__total_cols

    @property
    def maze_background(self) -> PixelImage:
        return self.__maze_background

    def x_y_to_col_row(self, x: int, y: int) -> tuple[Annotated[int, "col"], Annotated[int, "row"]]:
        return int(x / self.__cell_size), int(y / self.__cell_size)

    @property
    def maze_wrapper_x_y(self) -> tuple[int, int]:
        return int(self.__maze_wrapper.position.x), int(self.__maze_wrapper.position.y)

    @property
    def maze_wrapper(self) -> GridImage:
        return self.__maze_wrapper
