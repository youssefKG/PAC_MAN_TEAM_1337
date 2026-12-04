import math
import random
from src.core import Engine, PixelImage, PngImage, FrameImage, ImageType, Vector2
from .ghost import __Ghost
from src.pacman.scenes.common.maze import Maze
from src.enums import Direction, Wall
from typing import override, final


@final
class Pinky(__Ghost):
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
        self._path: str = "src/assests/frames/pinky.png"
        self._ghost: FrameImage = self._new_ghost()

        self._directions: dict[tuple[int, int], Direction] = {
                (-1, 0): Direction(0),
                (0, 1): Direction(1),
                (1, 0): Direction(2),
                (0, -1): Direction(3)
        }
        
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
        print(self._direction, "direction")
        self._ghost.update(elapsed_time)

    def change_direction(self, new_direction: Direction) -> None:
        self.__next_direction = new_direction

    @override
    def _get_available_directions(self, row: int, col: int) -> list[tuple[int, int]]:
        available_cells: list[tuple[int, int]] = []
        hexa_cell = self._maze.maze_hexa[row][col]

        #NORTH
        if row > 0 and not self._maze.has_border(hexa_cell, 0):
            available_cells.append((row - 1, col))
        #EAST
        if col < self._maze.vertical_cells - 1 and not self._maze.has_border(hexa_cell, 1):
            available_cells.append((row, col + 1))
        #SOUTH
        if row < self._maze.vertical_cells - 1 and not self._maze.has_border(hexa_cell, 2):
            available_cells.append((row + 1, col))
        #WEST
        if col > 0 and not self._maze.has_border(hexa_cell, 3):
            available_cells.append((row, col - 1))

        return available_cells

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

    @override # for pacman and ghosts
    def _can_switch_direction(
        self,
        ghost_position: tuple[int, int],
        ghost_col: int, ghost_row: int,
        pacman_col: int, pacman_row: int
    ) -> None:
        x, y = ghost_position
        ghost_cell = (ghost_row, ghost_col)
        pacman_cell = (pacman_row, pacman_col)

        if self._last_decision_cell == ghost_cell:
            return

        shortest_path = self.__get_shortest_path(ghost_cell, pacman_cell)
        # length smaller than 2 can be collide  with pacman and finish the game
        if len(shortest_path) <= 2:
            return
        current_cell_row, current_cell_col = shortest_path[0]
        next_cell_row, next_cell_col = shortest_path[1]
        ghost_cell_x, ghost_cell_y = (
            current_cell_col * self._maze.cell_size + self._maze.cell_border_size,
            current_cell_row * self._maze.cell_size + self._maze.cell_border_size
        )
        distance = math.dist((int(x), int(y)), (int(ghost_cell_x), int(ghost_cell_y)))
        direction = self._directions.get((
            next_cell_row - current_cell_row, 
            next_cell_col - current_cell_col
        ))

        if distance > self._maze.cell_size * .2:
            return
        self._last_decision_cell = ghost_cell
        self._direction = direction

    def position(self) -> Vector2:
        return self._ghost.position
