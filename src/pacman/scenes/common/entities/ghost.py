import math
from typing import override
from abc import ABC, abstractmethod

from src.pacman.scenes.common.entities.living_entity import LivingEntity
from src.core import Engine, PixelImage, PngImage, FrameImage, ImageType, Vector2
from src.pacman.scenes.common.maze import Maze, Cell
from src.enums import Direction 
from .pacman import Pacman

from enum import Enum, auto

class GhostState(Enum):
    NORMAL = auto()
    FRIGHTENED = auto()
    RESPAWN = auto()
    RANDOM = auto()
    PACMAN_RESPAWN = auto()


class Ghost(LivingEntity, ABC):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        size: int,
        position: tuple[int, int],
        maze: Maze,
        speed: int = 10,
        pacman: Pacman | None = None
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed
        )
        self._path: str
        self._next_cell: Cell | None = None
        self._pacman: Pacman | None = pacman

        self._ghost: FrameImage = self._new_ghost()
        self._killed_ghost: FrameImage = self._new_killed_ghost()
        self._current_ghost: FrameImage = self._ghost

        self._directions: dict[tuple[int, int], Direction] = {
                (-1, 0): Direction.UP,
                (0, 1): Direction.RIGHT,
                (1, 0): Direction.DOWN,
                (0, -1): Direction.LEFT
        }
 
        self._ghost_state: GhostState = GhostState.NORMAL

    def mount(self) -> None:
        self._current_ghost.mount()

    def unmount(self) -> None:
        self._current_ghost.unmount()

    @property
    def state(self) -> GhostState:
        return self._ghost_state

    def change_state(self, new_state: GhostState) -> None:
        self._ghost_state = new_state


    def _new_killed_ghost(self) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=self._size,
            height=self._size,
            path="src/assests/frames/greenGhost.png",
            time_per_frame=.15,
            position=self._position,
            frames=8
        ).set_parent(self._parent).create()

    def _new_ghost(self) -> FrameImage:
        return self._engine.new_image(
        image_type=ImageType.FRAME_IMAGE,
        width=self._size,
        height=self._size,
        path=self._path,
        time_per_frame=.15,
        position=self._position,
        frames=8
    ).set_parent(self._parent).create()

    @override
    @abstractmethod
    def update(self) -> None:
        ...

    @override
    def position(self) -> Vector2:
        return self._ghost.position

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return int(self._ghost.position.x - self._maze.position.x), int(self._ghost.position.y - self._maze.position.y)


    def _get_available_cells(self, cell: Cell) -> list[Cell]:
        available_cells: list[Cell] = []

        if not cell.north and cell.row > 0:
            north_cell: Cell = self._maze.cells[cell.row - 1][cell.col]
            available_cells.append(north_cell)

        if not cell.east and cell.col < self._maze.total_cols - 1:
            east_cell: Cell = self._maze.cells[cell.row][cell.col + 1]
            available_cells.append(east_cell)

        if not cell.south and cell.row < self._maze.total_rows - 1:
            south_cell: Cell = self._maze.cells[cell.row + 1][cell.col]
            available_cells.append(south_cell)

        if not cell.west and cell.col > 0:
            west_cell: Cell = self._maze.cells[cell.row][cell.col - 1]
            available_cells.append(west_cell)

        return available_cells


    def _get_forward_neighbors(self, ghost_cell: Cell) -> list[Cell]:
        neighboring_cells = self._get_available_cells(ghost_cell)
        if len(neighboring_cells) <= 1 or self._direction is None:
            return neighboring_cells

        return [
            cell for cell in neighboring_cells
            if self._directions.get((ghost_cell.row - cell.row, ghost_cell.col - cell.col)) != self._direction
        ]

    def _choose_normal_cell(self, ghost_cell: Cell, pacman_cell: Cell) -> Cell | None:
        return min(
            self._get_forward_neighbors(ghost_cell),
            key=lambda cell: math.dist((cell.x, cell.y), (pacman_cell.x, pacman_cell.y)),
            default=None,
        )

    def _get_available_directions(self, row: int, col: int) -> list[Direction]:
        hexa_cell = self._maze.maze_hexa[row][col]

        directions = [
            direction
            for direction in Direction
            if not self._maze.has_border(hexa_cell, direction.value)
        ]

        if self._direction is not None and len(directions) > 1:
            opposite_direction = Direction((self._direction.value + 2) % 4)
            if opposite_direction in directions:
                directions.remove(opposite_direction)
        return directions

    def _get_ghost_cell_boundary(self, ghost_x: int, ghost_y: int) -> Cell:
        ghost_col, ghost_row = self._maze.x_y_to_col_row(ghost_x, ghost_y)
        ghost_cell = self._maze.cells[ghost_row][ghost_col]

        if self._next_cell is None:
            return ghost_cell

        match self._direction:
            case Direction.UP:
                ghost_y += self._maze.cell_content_size
            case Direction.LEFT:
                ghost_x += self._maze.cell_content_size
            case _:
                ...
       
        ghost_col, ghost_row = self._maze.x_y_to_col_row(ghost_x, ghost_y)
        return self._maze.cells[ghost_row][ghost_col]
 
