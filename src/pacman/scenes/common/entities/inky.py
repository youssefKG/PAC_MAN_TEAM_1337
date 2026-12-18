import random
import math
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost
from src.pacman.scenes.common.maze import Maze, Cell
from typing import override, final
from src.enums import Direction


@final
class Inky(Ghost):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        size: int,
        position: tuple[int, int],
        maze: Maze,
        speed: int = 90,
        pacman_position: Vector2,
        pacman_direction: Direction | None = None
    ) -> None:
        self._path: str = "src/assests/frames/inky.png"
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed,
            pacman_position=pacman_position,
            pacman_direction=pacman_direction
        )
        self._ghost: FrameImage = self._new_ghost()

    def render(self) -> None:
        self._ghost.render()

    @override
    def update(self) -> None:
        pacman_x = self._pacman_position.x - self._maze.position.x
        pacman_y = self._pacman_position.y - self._maze.position.y
        pacman_cell = self.__get_cell_from_position(pacman_x, pacman_y)

        ghost_x = self._ghost.position.x - self._maze.position.x
        ghost_y = self._ghost.position.y - self._maze.position.y
        ghost_cell = self.__get_cell_from_position(ghost_x, ghost_y)
        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size
        )
        is_at_cell_center = math.dist((ghost_x, ghost_y), cell_center) == .0

        if is_at_cell_center or self._next_cell is None:
            available_cells = self._get_available_cells(ghost_cell) 
            if self._direction is not None and len(available_cells) > 1:
                reverse_direction = Direction((self._direction.value + 2) % 4)
                forward_options = [
                    cell
                    for cell in available_cells
                    if self._directions.get((
                        cell.row - ghost_cell.row,
                        cell.col - ghost_cell.col
                    )) != reverse_direction
                ]
                if forward_options:
                    available_cells = forward_options
            self._next_cell = random.choice(available_cells) if available_cells else None
            self._direction = self._directions.get((
                self._next_cell.row - ghost_cell.row,
                self._next_cell.col - ghost_cell.col
            )) if self._next_cell is not None else None

        speed = self._size * .02
        self.__advance(speed, ghost_x, ghost_y, ghost_cell, pacman_cell, pacman_x, pacman_y)

    def __get_cell_from_position(self, x: float, y: float) -> Cell:
        center_x = x + self._size / 2
        center_y = y + self._size / 2
        col, row = self._maze.x_y_to_col_row(int(center_x), int(center_y))
        return self._maze.cells[row][col]

    def __advance(
        self,
        step: float,
        x: float,
        y: float,
        current_cell: Cell,
        pacman_cell: Cell,
        pacman_x: float,
        pacman_y: float
    ) -> None:
        if self._next_cell is None or self._direction is None:
            return

        target_x = self._next_cell.x + self._maze.cell_border_size
        target_y = self._next_cell.y + self._maze.cell_border_size
        wall_check_cell = current_cell

        match self._direction:
            case Direction.UP:
                step = min(step, max(0, y - target_y))
                if wall_check_cell.north:
                    north_limit = wall_check_cell.y + self._maze.cell_border_size
                    step = min(step, max(0, y - north_limit))
                self._ghost.position.y -= step
            case Direction.DOWN:
                step = min(step, max(0, target_y - y))
                if wall_check_cell.south:
                    south_limit = wall_check_cell.y + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, south_limit - y))
                self._ghost.position.y += step
            case Direction.LEFT:
                step = min(step, max(0, x - target_x))
                if wall_check_cell.west:
                    west_limit = wall_check_cell.x + self._maze.cell_border_size
                    step = min(step, max(0, x - west_limit))
                self._ghost.position.x -= step
            case Direction.RIGHT:
                step = min(step, max(0, target_x - x))
                if wall_check_cell.east:
                    east_limit = wall_check_cell.x + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, east_limit - x))
                self._ghost.position.x += step

    def _get_available_cells(self, cell: Cell) -> list[Cell]:
        available_cells: list[Cell] = []

        #NORTH
        if not cell.north and cell.row > 0:
            north_cell: Cell = self._maze.cells[cell.row - 1][cell.col]
            available_cells.append(north_cell)
        
        #EAST
        if not cell.east and cell.col < self._maze.total_cols - 1:
            east_cell: Cell = self._maze.cells[cell.row][cell.col + 1]
            available_cells.append(east_cell)

        #SOUTH
        if not cell.south and cell.row < self._maze.total_rows - 1:
            south_cell: Cell = self._maze.cells[cell.row + 1][cell.col]
            available_cells.append(south_cell)

        #WEST
        if not cell.west and cell.col > 0:
            west_cell: Cell = self._maze.cells[cell.row][cell.col - 1]
            available_cells.append(west_cell)

        return available_cells


    # def __get_open_cells(self, ghost_cell: Cell) -> list[Cell]:
    #     open_cells: list[Cell] = list()
    #
    #     if not ghost_cell.north and self._direction != Direction.DOWN:
    #         open_cells.append(self._maze.cells[ghost_cell.row - 1][ghost_cell.col])
    #     if not ghost_cell.east and self._direction != Direction.LEFT:
    #         open_cells.append(self._maze.cells[ghost_cell.row][ghost_cell.col + 1])
    #     if not ghost_cell.south and self._direction != Direction.UP:
    #         open_cells.append(self._maze.cells[ghost_cell.row + 1][ghost_cell.col])
    #     if not ghost_cell.west and self._direction != Direction.RIGHT:
    #         open_cells.append(self._maze.cells[ghost_cell.row][ghost_cell.col - 1])
    #     return open_cells
    #

