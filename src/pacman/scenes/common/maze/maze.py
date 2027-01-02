from typing import Annotated
from src.mazegenerator import MazeGenerator
from src.core import (
    BaseImage,
    Engine,
    ImageType,
    GridImage,
    RgbColors,
    Vector2,
    PixelImage,
    Container,
)
from .cell import Cell


class Maze:
    def __init__(
        self,
        engine: Engine,
        maze_generator: MazeGenerator,
        parent: BaseImage,
        total_rows: int,
        total_cols: int,
        size: float | int = 0.7,
        position: tuple[int | float, int | float] = (0.5, 0.5),
    ) -> None:
        self.__maze_generator: MazeGenerator = maze_generator
        self.__parent: BaseImage = parent
        self.__engine: Engine = engine
        self.__total_rows: int = total_rows
        self.__total_cols: int = total_cols
        self.__position: tuple[int | float, int | float] = position
        self.__maze_wrapper: GridImage = self.__new_maze_wrapper()
        self.__maze_wrapper_initial_x, self.__maze_wrapper_initial_y = (
            self.__maze_wrapper.position.x,
            self.__maze_wrapper.position.y,
        )
        self.__maze_background: Container = self.__new_maze_background()
        self.__maze_background_initial_x, self.__maze_background_init_y = (
            self.__maze_background.position.x,
            self.__maze_background.position.y,
        )
        self.__cell_size: int = self.__cell_dimension
        self.__cell_border_size: int = int(self.__cell_size * 0.1)
        self.__size: int | float = size
        self.__cell_content_size = self.__cell_size - (
            self.__cell_border_size * 2
        )
        self.__cell_size = (
            self.__cell_border_size * 2 + self.__cell_content_size
        )
        self.__cell_border_size = (
            self.__cell_size
            - self.__cell_content_size
            - self.__cell_border_size
        )
        self.__maze: PixelImage = self.__new_maze()
        self.__maze_initial_x, self.__maze_initial_y = (
            self.__maze.position.x,
            self.__maze.position.y,
        )
        self.__cells_42: list[tuple[int, int]] = list()
        self.__cells: list[list[Cell]] = self.__new_cells()

    def __new_maze_background(self) -> Container:
        maze_background: Container = (
            self.__engine.new_image(
                width=0.78,
                height=0.79,
                image_type=ImageType.CONTAINER,
                position=(0.498, 0.5),
            )
            .set_parent(self.__maze_wrapper)
            .to_center()
            .create()
        )
        # maze_background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return maze_background

    def __new_cells(self) -> list[list[Cell]]:
        cells: list[list[Cell]] = list()
        for row, hex_row in enumerate(self.__maze_generator.maze):
            cells_row: list[Cell] = list()
            for col, hex_num in enumerate(hex_row):
                cell: Cell = Cell(
                    hex_num=hex_num,
                    cell_size=self.__cell_size,
                    cell_border_size=self.__cell_border_size,
                    cell_content_size=self.__cell_content_size,
                    maze_img=self.__maze,
                    row=row,
                    col=col,
                    total_rows=self.__total_rows,
                    total_cols=self.__total_cols,
                )
                cells_row.append(cell)
                if cell.north and cell.south and cell.west and cell.east:
                    self.__cells_42.append((col, row))

            cells.append(cells_row)
        return cells

    def __new_maze(self) -> PixelImage:
        width: int = (
            self.__cell_border_size * 2 + self.__cell_content_size
        ) * self.__total_cols
        height: int = (
            self.__cell_border_size * 2 + self.__cell_content_size
        ) * self.__total_rows
        maze: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=width,
                height=height,
                position=(0.5, 0.5),
            )
            .set_parent(self.__maze_background)
            .to_center()
            .create()
        )
        maze.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return maze

    def __new_maze_wrapper(self) -> GridImage:
        max_cells: int = max(self.__total_cols, self.__total_rows)
        size: int = min(self.__parent.height, self.__parent.width)
        cell_size: int = int(size * 0.8 / max_cells)
        width = cell_size * self.__total_cols
        height = cell_size * self.__total_rows
        return (
            self.__engine.new_image(
                image_type=ImageType.GRID_IMAGE,
                width=width,
                height=height,
                total_cols=5,
                total_rows=4,
                col=0,
                row=2,
                path="src/assests/menu/green_menu.png",
                position=self.__position,
            )
            .set_parent(self.__parent)
            .to_center()
            .create()
        )

    @property
    def __cell_dimension(self) -> int:
        min_size: int = min(
            self.__maze_background.width, self.__maze_background.height
        )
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

    def mount(self) -> None:
        self.__maze_wrapper.mount()
        # self.__maze_background.mount()
        self.__maze.mount()

    def unmount(self) -> None:
        self.__maze_wrapper.unmount()
        # self.__maze_background.unmount()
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
    def maze_background(self) -> Container:
        return self.__maze_background

    def x_y_to_col_row(
        self, x: int, y: int
    ) -> tuple[Annotated[int, "col"], Annotated[int, "row"]]:
        return int(x / self.__cell_size), int(y / self.__cell_size)

    @property
    def maze_wrapper_x_y(self) -> tuple[int, int]:
        return int(self.__maze_wrapper.position.x), int(
            self.__maze_wrapper.position.y
        )

    @property
    def maze_wrapper(self) -> GridImage:
        return self.__maze_wrapper

    def move(self, x: float, y: float) -> None:
        self.__maze_wrapper.position.x += x
        self.__maze_wrapper.position.y += y

    def render(self) -> None:
        self.__maze_wrapper.render()
        self.__maze.render()

    def reset_position(self) -> None:
        self.__maze_wrapper.position.x, self.__maze_wrapper.position.y = (
            self.__maze_wrapper_initial_x,
            self.__maze_wrapper_initial_y,
        )
