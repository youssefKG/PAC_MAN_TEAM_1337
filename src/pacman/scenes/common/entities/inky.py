import random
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

    @override
    def update(self, elapsed_time: float) -> None:

        # TODO: make the step dynamic
        velocity: int = int(self._maze.cell_size * 1.5)
        step: int = int(max(1, int(velocity * elapsed_time)))
        ghost_x, ghost_y = self.position_on_maze()
        ghost_col, ghost_row = self._maze.x_y_to_col_row(ghost_x, ghost_y)
        cell: Cell = self._maze.cells[ghost_row][ghost_col]

        match self._direction:
            case Direction.UP:
                self._move_up(step, (ghost_x, ghost_y), cell)
            case Direction.DOWN:
                self._move_down(step, (ghost_x, ghost_y), cell)
            case Direction.LEFT:
                self._move_left(step, (ghost_x, ghost_y), cell)
            case Direction.RIGHT:
                self._move_right(step, (ghost_x, ghost_y), cell)
            case None:
                ...

        self._can_switch_direction((ghost_x, ghost_y), cell)
        self._ghost.update(elapsed_time)

    def change_direction(self, new_direction: Direction) -> None:
        self.__next_direction = new_direction


    @override # for pacman and ghosts
    def _can_switch_direction(
        self,
        ghost_position: tuple[int, int],
        ghost_cell: Cell
    ) -> None:
        # ghost move randomly
        x, y = ghost_position

        ghost_cell = self._get_ghost_cell_boundary(x, y)
        if self._next_cell != ghost_cell and self._next_cell is not None:
            return

        open_cells: list[Cell] = self.__get_open_cells(ghost_cell)
        if not open_cells:
            self._direction = Direction((self._direction.value + 2) % 4)
        else:
            random_cell = random.choice(open_cells)
            self._next_cell = random_cell
            self._direction = self._directions.get((
                self._next_cell.row - ghost_cell.row,
                self._next_cell.col - ghost_cell.col
            ))

    def __get_open_cells(self, ghost_cell: Cell) -> list[Cell]:
        open_cells: list[Cell] = list()
         
        if not ghost_cell.north and self._direction != Direction.DOWN:
            open_cells.append(self._maze.cells[ghost_cell.row - 1][ghost_cell.col])
        if not ghost_cell.east and self._direction != Direction.LEFT:
            open_cells.append(self._maze.cells[ghost_cell.row][ghost_cell.col + 1])
        if not ghost_cell.south and self._direction != Direction.UP:
            open_cells.append(self._maze.cells[ghost_cell.row + 1][ghost_cell.col])
        if not ghost_cell.west and self._direction != Direction.RIGHT:
            open_cells.append(self._maze.cells[ghost_cell.row][ghost_cell.col - 1])
        return open_cells


