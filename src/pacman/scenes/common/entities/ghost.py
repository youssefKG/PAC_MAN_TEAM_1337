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
        speed: int = 90,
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
        self._pacman = pacman

        self._ghost: FrameImage = self._new_ghost()
        self._killed_ghost: FrameImage = self._new_killed_ghost()
        self._current_ghost = self._ghost

        self._directions: dict[tuple[int, int], Direction] = {
                (-1, 0): Direction.UP,
                (0, 1): Direction.RIGHT,
                (1, 0): Direction.DOWN,
                (0, -1): Direction.LEFT
        }
 
        self._ghost_state: GhostState = GhostState.NORMAL

    @property
    def state(self) -> GhostState:
        return self._ghost_state

    def change_state(self, new_state: GhostState) -> None:
        # match new_state:
        #     case GhostState.NORMAL:
        #         self._killed_ghost.hide()
        #         self._ghost.display()
        #     case GhostState.FRIGHTENED:
        #         self._ghost.hide()
        #         self._killed_ghost.display()
        #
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

    def _move_up(self, step: int, ghost_position: tuple[int, int], cell: Cell) -> None:
        _, y = ghost_position 
        north_wall_y = cell.y + self._maze.cell_border_size
        distance_to_wall: int = y - north_wall_y
        if cell.north:
            step = max(0, min(step, distance_to_wall))
        elif 0 < distance_to_wall < step and self._next_direction != Direction.UP:
            step = distance_to_wall
        self._ghost.position.y -= step

    def _move_down(self, step: int, ghost_position: tuple[int, int], cell: Cell) -> None:
        _, y = ghost_position 
        south_wall_y = cell.y + self._maze.cell_content_size + self._maze.cell_border_size
        distance_to_wall: int = south_wall_y - (y + self._maze.cell_content_size)
        if cell.south:
            step = max(0, min(step, distance_to_wall))
        elif 0 < distance_to_wall < step and self._next_direction != Direction.DOWN:
            step = distance_to_wall
        self._ghost.position.y += step

    def _move_left(self, step: int, ghost_position: tuple[int, int], cell: Cell) -> None:
        x, _ = ghost_position 
        west_wall_x = cell.x + self._maze.cell_border_size
        distance_to_wall = x - west_wall_x
        if cell.west:
            step = max(0, min(step, distance_to_wall))
        elif 0 < distance_to_wall < step and self._next_direction != Direction.LEFT:
            step = distance_to_wall
        self._ghost.position.x -= step

    def _move_right(self, step: int, ghost_position: tuple[int, int], cell: Cell) -> None:
        x, _ = ghost_position 
        east_wall_x = cell.x + self._maze.cell_content_size + self._maze.cell_border_size
        distance_to_wall: int = east_wall_x - (x + self._size)
        if cell.east:
            step =  max(0, min(step, distance_to_wall))
        elif 0 < distance_to_wall < step and self._next_direction != Direction.RIGHT:
            step = distance_to_wall
        self._ghost.position.x += step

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
 
