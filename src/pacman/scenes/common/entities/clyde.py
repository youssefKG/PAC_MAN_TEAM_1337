import math
import random
from src.core import Engine, PixelImage, PngImage, FrameImage, ImageType, Vector2
from .ghost import __Ghost
from src.pacman.scenes.common.maze import Maze
from typing import override
from src.enums import Direction, Wall

class Clyde(__Ghost):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        size: int,
        position: tuple[int, int],
        maze: Maze,
        speed: int = 90
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed
        )
        self._path : str = "src/assests/frames/clyde.png"
        self._ghost = self._new_ghost()

    @override
    def update(self, elapsed_time: float, pacman_cell: tuple[int, int]) -> None:

        # TODO: make the step dynamic
        pacman_row, pacman_col = pacman_cell
        step: int = int(self._maze.cell_size * elapsed_time) + 1
        ghost_position_in_maze = int(self._ghost.position.x - self._parent.position.x), int(self._ghost.position.y - self._parent.position.y)
        x, y = ghost_position_in_maze
        col = int(x / self._maze.cell_size)
        row = int(y / self._maze.cell_size)

        self._can_switch_direction(ghost_position_in_maze, col, row, pacman_col, pacman_row)
        match self._direction:
            case Direction.UP:
                self._move_up(step, ghost_position_in_maze, col, row)
            case Direction.DOWN:
                self._move_down(step, ghost_position_in_maze, col, row)
            case Direction.LEFT:
                self._move_left(step, ghost_position_in_maze, col, row)
            case Direction.RIGHT:
                self._move_right(step, ghost_position_in_maze, col, row)
            case None:
                ...
        self._ghost.update(elapsed_time)

    def change_direction(self, new_direction: Direction) -> None:
        self.__next_direction = new_direction


    @override # for pacman and ghosts
    def _can_switch_direction(
        self,
        ghost_position: tuple[int, int],
        ghost_col: int, ghost_row: int,
        pacman_col: int, pacman_row: int
    ) -> None:
        # HERE!!!! pacman check only neighbors cell if pacman inside them run shortest_path
        # else move randomely in cell
        x, y = ghost_position
        ghost_cell = (ghost_row, ghost_col)
        pacman_cell = (pacman_row, pacman_col)
        
        if self._last_decision_cell == ghost_cell:
            return

        surrounding_cells = self.__surrounding_cells(ghost_row, ghost_col)
        if pacman_cell not in surrounding_cells:
            directions = self._get_available_directions(ghost_row, ghost_col)
            if not directions:
                return 
            cell_x = ghost_col * self._maze.cell_size + self._maze.cell_border_size
            cell_y = ghost_row * self._maze.cell_size + self._maze.cell_border_size
            distance = math.dist((x, y), (cell_x, cell_y))
            if distance > self._maze.cell_size * .2:
                return
            self._next_direction = random.choice(directions)
            self._direction = self._next_direction

            self._last_decision_cell = ghost_cell 
            self._ghost.position.add(
                x=cell_x - x,
                y=cell_y - y
            )
            return

        shortest_path: list[tuple[int, int]] = self.__get_shortest_path(
            ghost_cell, pacman_cell
        )
        if len(shortest_path) <= 2:
            return
        current_cell_row, current_cell_col = shortest_path[0]
        next_cell_row, next_cell_col = shortest_path[1]
        ghost_cell_x, ghost_cell_y = (
            current_cell_col * self._maze.cell_size + self._maze.cell_border_size,
            current_cell_row * self._maze.cell_size + self._maze.cell_border_size
        )
        distance = math((int(x), int(y)), (int(ghost_cell_x), int(ghost_cell_y)))
        direction = self._directions.get((
            next_cell_row - current_cell_row,
            next_cell_col - current_cell_col
        ))

        if distance > self._maze.cell_size * .2:
            return
        self._last_decision_cell = ghost_cell
        self._direction = direction
 
    def __get_shortest_path(
        self,
        ghost_cell: tuple[int, int],
        pacman_cell: tuple[int, int]
    ) -> list[tuple[int, int]]:

        visited_cells: set[tuple[int, int]] = set()
        my_queue: list[list[tuple[int, int]]] = list()

        my_queue.append([ghost_cell])
        visited_cells.add(ghost_cell)

        while my_queue:
            current_path: list[tuple[int, int]] = my_queue.pop(0)
            current_row, current_col = current_path[-1]
            
            if (current_row, current_col) == pacman_cell:
                return current_path

            neighbors_cell = self._get_available_directions(current_row, current_col)

            for neighbor_cell in neighbors_cell:
                if neighbor_cell not in visited_cells:
                    visited_cells.add(neighbor_cell)
                    new_path: list[tuple[int, int]] = current_path + [neighbor_cell]
                    my_queue.append(new_path)
        return []

    def __surrounding_cells(self, row: int, col: int) -> list[tuple[int, int]]:
        
        return [
            (row - 1, col), # north
            (row, col + 1), # east
            (row + 1, col), # south
            (row, col - 1)  # west
        ]

    def position(self) -> Vector2:
        return self._ghost.position


