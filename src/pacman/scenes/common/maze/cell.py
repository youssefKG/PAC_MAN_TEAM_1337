from typing import override
from enum import Enum
from src.core import PixelImage, RgbColors


class Wall(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


class Cell:
    def __init__(
        self,
        *,
        hex_num: int,
        cell_size: int,
        cell_border_size: int,
        cell_content_size: int,
        maze_img: PixelImage,
        row: int,
        col: int,
        total_rows: int,
        total_cols: int,
    ) -> None:
        self.__row: int = row
        self.__col: int = col
        self.__cell_size: int = cell_size
        self.__cell_content_size: int = cell_content_size
        self.__cell_border_size = cell_border_size
        self.__north_wall: bool = self.__has_border(hex_num, Wall.NORTH.value)
        self.__east_wall: bool = self.__has_border(hex_num, Wall.EAST.value)
        self.__south_wall: bool = self.__has_border(hex_num, Wall.SOUTH.value)
        self.__west_wall: bool = self.__has_border(hex_num, Wall.WEST.value)
        self.__maze_img: PixelImage = maze_img
        self.__x: int = self.__cell_size * col
        self.__y: int = self.__cell_size * row
        self.__is_cell_42: bool = (
            self.__west_wall
            and self.__north_wall
            and self.__south_wall
            and self.__east_wall
        )
        self.__total_rows: int = total_rows
        self.__total_cols: int = total_cols

    def __has_border(self, cell_hexa: int, direction: int) -> bool:
        return (cell_hexa & (1 << direction)) != 0

    def draw(self) -> None:
        start_x: int
        start_y: int
        end_x: int
        end_y: int
        if self.__north_wall:
            start_x = self.__x - self.__cell_border_size
            start_y = self.__y - self.__cell_border_size
            end_x = start_x + self.__cell_size + (self.__cell_border_size * 2)
            end_y = start_y + (self.__cell_border_size * 2)
            if self.__col == 0:
                start_x += self.__cell_border_size
            if self.__row == 0:
                start_y += self.__cell_border_size
            if self.__col == self.__total_rows - 1:
                end_x -= self.__cell_border_size
            self.__maze_img.np_put_pixel(
                start_x, end_x, start_y, end_y, RgbColors.GREEN
            )

        if self.__east_wall:
            start_x = (
                self.__x + self.__cell_border_size + self.__cell_content_size
            )
            start_y = self.__y - self.__cell_border_size
            end_x = start_x + (self.__cell_border_size * 2)
            end_y = start_y + self.__cell_size + (self.__cell_border_size * 2)
            if self.__col == self.__total_cols - 1:
                end_x -= self.__cell_border_size
            if self.__row == 0:
                start_y += self.__cell_border_size
            if self.__row == self.__total_rows - 1:
                end_y -= self.__cell_border_size
            self.__maze_img.np_put_pixel(
                start_x, end_x, start_y, end_y, RgbColors.GREEN
            )

        if self.__south_wall:
            start_x = self.__x
            start_y = (
                self.__y + self.__cell_content_size + self.__cell_border_size
            )
            end_x = start_x + self.__cell_size
            end_y = start_y + (self.__cell_border_size * 2)
            if self.__row == self.__total_rows - 1:
                end_y -= self.__cell_border_size
            if self.__col == 0:
                start_x += self.__cell_border_size
            if self.__col == self.__total_rows - 1:
                end_x -= self.__cell_border_size

            self.__maze_img.np_put_pixel(
                start_x, end_x, start_y, end_y, RgbColors.GREEN
            )
        if self.__west_wall:
            start_x = self.__x - self.__cell_border_size
            start_y = self.__y - self.__cell_border_size
            end_x = start_x + (self.__cell_border_size * 2)
            end_y = start_y + self.__cell_size + (self.__cell_border_size * 2)
            if self.__col == 0:
                start_x += self.__cell_border_size
            if self.__row == 0:
                start_y += self.__cell_border_size
            if self.__row == self.__total_rows - 1:
                end_y -= self.__cell_border_size
            self.__maze_img.np_put_pixel(
                start_x, end_x, start_y, end_y, RgbColors.GREEN
            )

        if self.__is_cell_42:
            start_x = self.__x + self.__cell_border_size
            end_x = start_x + self.__cell_content_size
            start_y = self.__y + self.__cell_border_size
            end_y = start_y + self.__cell_content_size
            self.__maze_img.np_put_pixel(
                start_x, end_x, start_y, end_y, RgbColors.WHITE
            )

    @property
    def north(self) -> bool:
        return self.__north_wall

    @property
    def south(self) -> bool:
        return self.__south_wall

    @property
    def west(self) -> bool:
        return self.__west_wall

    @property
    def east(self) -> bool:
        return self.__east_wall

    @property
    def x(self) -> int:
        return self.__x

    @property
    def y(self) -> int:
        return self.__y

    @property
    def row(self) -> int:
        return self.__row

    @property
    def col(self) -> int:
        return self.__col

    @property
    def is_42_cell(self) -> bool:
        return self.__is_cell_42

    @override
    def __str__(self) -> str:
        return f"{self.__col}, {self.__row}"

    def is_equal(self, cell: "Cell") -> bool:
        return self.__col == cell.col and self.__row == cell.row
