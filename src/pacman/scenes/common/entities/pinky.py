import math
import random
from src.core import Engine, PixelImage, PngImage, FrameImage, ImageType, Vector2
from .ghost import __Ghost
from src.pacman.scenes.common.maze import Maze
from src.enums import Direction, Wall
from typing import override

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
        self._ghost = self._new_ghost()
        
    @override
    def update(self, elapsed_time: float) -> None:

        # TODO: make the step dynamic
        step: int = int(self._maze.cell_size * elapsed_time) + 1
        ghost_position_in_maze = int(self._ghost.position.x - self._parent.position.x), int(self._ghost.position.y - self._parent.position.y)
        x, y = ghost_position_in_maze
        col = int(x / self._maze.cell_size)
        row = int(y / self._maze.cell_size)

        self._can_switch_direction(ghost_position_in_maze, col, row)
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
        col: int,
        row: int
    ) -> None:
        x, y = ghost_position
        current_cell = (row, col)

        if self._last_decision_cell == current_cell:
            return

        directions = self._get_available_directions(row, col)
        self.__switch_direction(ghost_position, col, row, directions)

    def __switch_direction(
        self,
        ghost_position: tuple[int, int],
        col: int, row: int, 
        directions: list[Direction]
    ) -> None:
       
        if not directions:
            return

        cell_x = col * self._maze.cell_size + self._maze.cell_border_size
        cell_y = row * self._maze.cell_size + self._maze.cell_border_size

        distance = math.dist((ghost_position[0], ghost_position[1]), (cell_x, cell_y))

        if distance > self._maze.cell_size * 0.2:
            return
        # will run run bfs and take next_cell
        cell_x_pacman, cell_y_pacman = self.get_pacman_cell()
        self.run_bfs(cell_x_pacman, cell_y_pacman)

        self._next_direction = random.choice(directions)
        self._direction = self._next_direction

        self._last_decision_cell = current_cell

        self._ghost.position.add(
            x=cell_x - x,
            y=cell_y - y
        )


    def position(self) -> Vector2:
        return self._ghost.position
