import random
import math
import time
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost
from src.pacman.scenes.common.maze import Maze, Cell
from typing import override, final
from src.enums import Direction
from .pacman import Pacman


@final
class Blinky(Ghost):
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
        self._path: str = "src/assests/frames/blinky.png"
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed,
            pacman=pacman
        )
        self.__start_cell: Cell = self._maze.cells[0][0]
        self.__current_cell: Cell = self.__start_cell
        self.last_direction: Direction | None = None
        self.__shortest_path: list[Cell] = []
        self.__is_eaten: bool = False
        self.__return_to_cell_center: bool = False
        self.__revive_time: float | None = None

    def __are_on_same_cell(self, ghost_cell: Cell, pacman_cell: Cell) -> bool:
        return ghost_cell == pacman_cell

    @override
    def update(self) -> None:
        if self._pacman is None:
            return

        pacman_position = self._pacman.position()
        pacman_x = pacman_position.x - self._maze.position.x
        pacman_y = pacman_position.y - self._maze.position.y
        ghost_x = self._current_ghost.position.x - self._maze.position.x
        ghost_y = self._current_ghost.position.y - self._maze.position.y
        pacman_cell = self.__get_cell_from_position(pacman_x, pacman_y)
        ghost_cell = self.__get_cell_from_position(ghost_x, ghost_y)
        if not self.__is_eaten and self.is_collide(self._pacman):
            self.__is_eaten = True
            self.__shortest_path = []
            self.last_direction = self._direction
            self.__return_to_cell_center = True
            self._switch_ghost_image(self._killed_ghost)

        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size,
        )
        at_cell_center = math.dist((ghost_x, ghost_y), cell_center) == 0

        # A collision can happen halfway between cells. Finish returning to
        # the current cell center before selecting a new path direction.
        if self.__is_eaten and self.__return_to_cell_center:
            if at_cell_center:
                self.__return_to_cell_center = False
            else:
                dx = cell_center[0] - ghost_x
                dy = cell_center[1] - ghost_y
                if abs(dx) >= abs(dy) and dx != 0:
                    self._direction = Direction.RIGHT if dx > 0 else Direction.LEFT
                elif dy != 0:
                    self._direction = Direction.DOWN if dy > 0 else Direction.UP
                self.__current_cell = ghost_cell
                self._advance(self._size * .02, ghost_x, ghost_y, ghost_cell, ghost_cell)
                return

        if self.__is_eaten and ghost_cell == self.__start_cell and at_cell_center:
            if self.__revive_time is None:
                self.__revive_time = time.time()
            
            print(self.__revive_time, time.perf_counter())
            if time.time() >= self.__revive_time + 3:
                self.__is_eaten = False
                self.__shortest_path = []
                self.last_direction = self._direction
                self._direction = None
                self._switch_ghost_image(self._ghost)
                self.__revive_time = None
                return
        
        if at_cell_center or not self.__shortest_path:
            target_cell = self.__start_cell if self.__is_eaten else pacman_cell
            self.__shortest_path = self.__get_shortest_path(ghost_cell, target_cell)
            if len(self.__shortest_path) <= 1:
                if self.__is_eaten and ghost_cell == self.__start_cell and not at_cell_center:
                    dx = cell_center[0] - ghost_x
                    dy = cell_center[1] - ghost_y
                    if abs(dx) >= abs(dy) and dx != 0:
                        self._direction = Direction.RIGHT if dx > 0 else Direction.LEFT
                    elif dy != 0:
                        self._direction = Direction.DOWN if dy > 0 else Direction.UP
                    else:
                        self._direction = None
                    self.__current_cell = ghost_cell
                    self._advance(self._size * .02, ghost_x, ghost_y, ghost_cell, ghost_cell)
                    return
                self.last_direction = self._direction
                self._direction = None
                return
            self.__current_cell = self.__shortest_path[1]
            self.last_direction = self._direction
            self._direction = self.__get_next_direction_by_cell(ghost_cell, self.__current_cell)

        self._advance(self._size * .02, ghost_x, ghost_y, ghost_cell, self.__current_cell)

    def get_direction(self, x: float, y: float, cell: Cell) -> Direction | None:
        left = cell.x + self._maze.cell_border_size
        right = left + self._maze.cell_content_size
        top = cell.y + self._maze.cell_border_size
        bottom = top + self._maze.cell_content_size

        if x <= left:
            return Direction.LEFT
        if x + self._size >= right:
            return Direction.RIGHT
        if y <= top:
            return Direction.UP
        if y + self._size >= bottom:
            return Direction.DOWN

        return None

    def _switch_ghost_image(self, image: FrameImage) -> None:
        position = self._current_ghost.position
        image.position.x = position.x
        image.position.y = position.y
        self._current_ghost.unmount()
        self._current_ghost = image
        self._current_ghost.mount()


    def _advance(self, step: float, x: float, y: float, cell: Cell, target_cell: Cell) -> None:
        target_x = target_cell.x + self._maze.cell_border_size
        target_y = target_cell.y + self._maze.cell_border_size

        match self._direction:
            case Direction.UP:
                step = min(step, max(0, y - target_y))
                if cell.north:
                    north_wall_y = cell.y + self._maze.cell_border_size
                    step = min(step, max(0, y - north_wall_y))
                self._current_ghost.position.y -= step
            case Direction.DOWN :
                if cell.south:
                    south_limit = cell.y + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, south_limit - y))
                step = min(step, max(0, target_y - y))
                self._current_ghost.position.y += step
            case Direction.LEFT:
                step = min(step, max(0, x - target_x))
                if cell.west:
                    west_wall_x: int = cell.x + self._maze.cell_border_size
                    step = min(step, max(0, x - west_wall_x))
                self._current_ghost.position.x -= step
            case Direction.RIGHT:
                step = min(step, max(0, target_x - x))
                if cell.east:
                    east_limit = cell.x + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, east_limit - x))
                self._current_ghost.position.x += step
            case None:
                ...

   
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


    def __need_new_path(self, ghost_x: float, ghost_y: float, ghost_cell: Cell) -> bool:
        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size
        )

        distance = math.dist((ghost_x, ghost_y), cell_center)
        if not distance or len(self.__shortest_path) <= 1:
            return True
        return False

    def __get_cell_from_position(self, x: float, y: float) -> Cell:
        center_x = x + self._size / 2
        center_y = y + self._size / 2
        col, row = self._maze.x_y_to_col_row(int(center_x), int(center_y))
        return self._maze.cells[row][col]

    def __get_next_direction_by_cell(self, ghost_cell: Cell, next_cell: Cell) -> Direction:
        direction = self._directions.get((
                next_cell.row - ghost_cell.row,
                next_cell.col - ghost_cell.col
        ))
        return direction

    def render(self) -> None:
        self._current_ghost.render()

    def __get_shortest_path(
        self,
        ghost_cell: Cell,
        pacman_cell: Cell
    ) -> list[Cell]:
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

    def __get_target_cell(self, pacman_row: int, pacman_col: int) -> Cell:
        cell: Cell = self._maze.cells[pacman_row][pacman_col]

        if self._pacman_direction == None:
            return cell

        elif self._pacman_direction == Direction.UP:
            pacman_row -= 4
            max_target_row = max(0, pacman_row)
            return self._maze.cells[max_target_row][pacman_col]
        
        elif self._pacman_direction == Direction.RIGHT:
            pacman_col += 4
            min_target_col = min(self._maze.total_cols - 1, pacman_col)
            return self._maze.cells[pacman_row][min_target_col]
        
        elif self._pacman_direction == Direction.DOWN:
            pacman_row += 4
            min_target_row = min(self._maze.total_rows - 1, pacman_row)
            return self._maze.cells[min_target_row][pacman_col]
        
        elif self._pacman_direction == Direction.LEFT:
            pacman_col -= 4
            max_target_col = max(0, pacman_col)
            return self._maze.cells[pacman_row][max_target_col]

        return cell

    def position_on_maze(self) -> tuple[int, int]:
        return int(self._current_ghost.position.x - self._maze.position.x), int(self._current_ghost.position.y - self._maze.position.y)

    def direction(self) -> Direction | None:
        return self._direction
