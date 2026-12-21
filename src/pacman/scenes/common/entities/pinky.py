import random
import math
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost
from src.pacman.scenes.common.maze import Maze, Cell
from typing import override, final
from src.enums import Direction
from .pacman import Pacman


@final
class Pinky(Ghost):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        size: int,
        position: tuple[int, int],
        maze: Maze,
        speed: int = 2,
        pacman: Pacman | None = None
    ) -> None:
        self._path: str = "src/assests/frames/pinky.png"
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed,
            pacman=pacman
        )
        self._ghost: FrameImage = self._new_ghost()

        self.__shortest_path: list[Cell] = []
        self.__target_direction: Direction | None = None
        self.__path_direction: Direction | None = None
        self.__previous_cell: Cell | None = None
        self.__last_pacman_position: tuple[float, float] | None = None

    def __pacman_on_surrounding_cells(self, ghost_cell: Cell, pacman_cell: Cell) -> bool:
        ghost_row, ghost_col = ghost_cell.row, ghost_cell.col
        pacman_row, pacman_col = pacman_cell.row, pacman_cell.col
        difference_row = abs(ghost_row - pacman_row)
        difference_col = abs(ghost_col - pacman_col)
        if 0 <= difference_row <= 1 and 0 <= difference_col <= 1:
            return True
        return False

    @override
    def update(self) -> None:
        if self._pacman is None:
            return

        pacman_position = self._pacman.position()
        pacman_xy = (pacman_position.x, pacman_position.y)
        pacman_is_moving = (
            self.__last_pacman_position is not None
            and pacman_xy != self.__last_pacman_position
        )
        self.__last_pacman_position = pacman_xy
        pacman_direction = self._pacman.direction if pacman_is_moving else None
        pacman_x = pacman_position.x - self._maze.position.x
        pacman_y = pacman_position.y - self._maze.position.y
        ghost_x = self._ghost.position.x - self._maze.position.x
        ghost_y = self._ghost.position.y - self._maze.position.y

        pacman_cell = self.__get_cell_from_position(pacman_x, pacman_y)
        ghost_cell = self.__get_cell_from_position(ghost_x, ghost_y)
        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size
        )

        is_at_cell_center = math.dist((ghost_x, ghost_y), cell_center) == 0

        if is_at_cell_center and len(self.__shortest_path) > 1 and ghost_cell == self.__shortest_path[1]:
            self.__previous_cell = self.__shortest_path[0]
            self.__shortest_path.pop(0)

        target_cell = self.__get_target_cell(pacman_cell.row, pacman_cell.col, pacman_direction)
        escape_cell = (
            self.__get_escape_cell(ghost_cell, pacman_cell)
            if is_at_cell_center and self.__is_in_pacman_surroundings(ghost_cell, pacman_cell)
            else None
        )

        if escape_cell is not None:
            self.__shortest_path = self.__get_shortest_path(ghost_cell, escape_cell)
            self.__path_direction = pacman_direction
        elif target_cell is None:
            needs_path = not self.__shortest_path or len(self.__shortest_path) <= 1
            if needs_path and (is_at_cell_center or not self.__shortest_path):
                target_cell = self.__get_random_target_cell(ghost_cell)
                self.__shortest_path = self.__get_shortest_path(ghost_cell, target_cell)
                self.__path_direction = None
        else:
            needs_path = (
                not self.__shortest_path
                or len(self.__shortest_path) <= 1
            )
            if needs_path:
                self.__shortest_path = self.__get_shortest_path(ghost_cell, target_cell)
                self.__path_direction = self.__target_direction

        if len(self.__shortest_path) > 1 and (is_at_cell_center or self._direction is None):
            self._direction = self.__get_next_direction_by_cell(
                self.__shortest_path[0], self.__shortest_path[1]
            )
        elif len(self.__shortest_path) <= 1:
            self._direction = None
        speed = self._size * .02
        if len(self.__shortest_path) > 1:
            self.__advance(speed, ghost_x, ghost_y, ghost_cell, self.__shortest_path[1])

    def __is_in_pacman_surroundings(self, ghost_cell: Cell, pacman_cell: Cell) -> bool:
        return (
            abs(ghost_cell.row - pacman_cell.row) <= 2
            and abs(ghost_cell.col - pacman_cell.col) <= 2
        )

    def __get_escape_cell(self, ghost_cell: Cell, pacman_cell: Cell) -> Cell | None:
        available_cells = self._get_available_cells(ghost_cell)
        if not available_cells:
            return None
        return max(
            available_cells,
            key=lambda cell: math.dist(
                (cell.row, cell.col),
                (pacman_cell.row, pacman_cell.col),
            ),
        )

    def __get_random_target_cell(self, ghost_cell: Cell) -> Cell:
        available_cells = self._get_available_cells(ghost_cell)
        forward_cells = [cell for cell in available_cells if cell != self.__previous_cell]
        if forward_cells:
            available_cells = forward_cells
        if not available_cells:
            return ghost_cell
        return random.choice(available_cells)

    def __get_cell_from_position(self, x: float, y: float) -> Cell:
        center_x = x + self._size / 2
        center_y = y + self._size / 2
        col, row = self._maze.x_y_to_col_row(int(center_x), int(center_y))
        return self._maze.cells[row][col]

    def __get_next_direction_by_cell(self, ghost_cell: Cell, next_cell: Cell) -> Direction | None:
        return self._directions.get((
                next_cell.row - ghost_cell.row,
                next_cell.col - ghost_cell.col
        ), None)

    def render(self) -> None:
        self._ghost.render()

    def _change_ghost_direction(self, direction: Direction) -> None:
        # target: FrameImage = 
        # match direction:
        #     case Direction.LEFT:
        #         target = self._ghost
        #     case Direction.RIGHT: # continue here 
        #         target = self._ghost
        #     case Direction.UP:
        #         return
        #     case Direction.DOWN:
        #         return
        # if target is self._ghost:
        #     return
        # target.position.x = self._ghost.position.x
        # target.position.y = self._ghost.position.y
        self._ghost.unmount()
        # self._ghost = target
        self._ghost = self._ghost
        self._ghost.mount()

    #__advance
    def __advance(
        self,
        step: float,
        x: float,
        y: float,
        current_cell: Cell,
        target_cell: Cell
    ) -> None:
        target_x = target_cell.x + self._maze.cell_border_size
        target_y = target_cell.y + self._maze.cell_border_size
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
            case _:
                ...

    def __get_shortest_path(
        self,
        ghost_cell: Cell,
        pacman_cell: Cell
    ) -> list[Cell]:
        # print("is_running....")
        visited_cells: set[Cell] = set()
        my_queue: list[list[Cell]] = list()

        my_queue.append([ghost_cell])
        visited_cells.add(ghost_cell)

        while my_queue:
            current_path: list[Cell] = my_queue.pop(0)            
            current_cell = current_path[-1]
             
            if current_cell == pacman_cell:
                return current_path

            open_cells = self._get_available_cells(current_cell)
            for cell in open_cells:
                if cell not in visited_cells:
                    visited_cells.add(cell)
                    new_path: list[Cell] = current_path + [cell]
                    my_queue.append(new_path)
        return []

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

    def __get_target_cell(
        self,
        pacman_row: int,
        pacman_col: int,
        pacman_direction: Direction | None
    ) -> Cell | None:

        self.__target_direction = pacman_direction

        if pacman_direction is None:
            return None

        if pacman_direction == Direction.UP:
            pacman_row = max(0, pacman_row - 4)
            return self._maze.cells[pacman_row][pacman_col]
        
        elif pacman_direction == Direction.RIGHT:
            pacman_col = min(self._maze.total_cols - 1, pacman_col + 4)
            return self._maze.cells[pacman_row][pacman_col]
        
        elif pacman_direction == Direction.DOWN:
            pacman_row = min(self._maze.total_rows - 1, pacman_row + 4)
            return self._maze.cells[pacman_row][pacman_col]
        
        elif pacman_direction == Direction.LEFT:
            pacman_col = max(0, pacman_col - 4)
            return self._maze.cells[pacman_row][pacman_col]

        return self._maze.cells[pacman_row][pacman_col]


    def direction(self) -> Direction | None:
        return self._direction
