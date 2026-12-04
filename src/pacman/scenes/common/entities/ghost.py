from typing import override
from abc import abstractmethod

from src.pacman.scenes.common.entities.living_entity import LivingEntity
from src.core import Engine, PixelImage, PngImage, FrameImage, ImageType, Vector2
from src.pacman.scenes.common.maze import Maze
from src.enums import Direction, Wall


class Ghost(LivingEntity):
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
        self._last_decision_cell: tuple[int, int] | None = None
        self.__pacman_position: Vector2 = pacman_position
        self._ghost: FrameImage = self._new_ghost()

    def _new_ghost(self) -> FrameImage:
        return self._engine.new_image(
        image_type=ImageType.FRAME_IMAGE,
        width=self._size,
        height=self._size,
        path=self._path,
        time_per_frame=.1,
        position=self._position,
        frames=8
    ).set_parent(self._parent).create()

    def _can_switch_direction(
        self,
        ghost_position: tuple[int, int],
        col: int,
        row: int
    ) -> None:
        _, _, _ = ghost_position, col, row
        ...

    @override
    @abstractmethod
    def update(self, elapsed_time: float) -> None:
        ...

    @override
    @abstractmethod
    def position(self) -> Vector2:
        return self._ghost.position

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

    def _move_up(self, step: int, ghost_position: tuple[int, int], col: int, row: int) -> None:
        _, y = ghost_position 
        next_y = y - step
        north_border_y = row * self._maze.cell_size + self._maze.cell_border_size
        has_north_wall = self._maze.has_border(
            self._maze.maze_hexa[row][col],
            Wall.NORTH.value
        )
        if not has_north_wall or next_y >= north_border_y:
            self._ghost.position.y -= step

    def _move_down(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        _, y = pacman_position
        has_south_border: bool = self._maze.has_border(
            self._maze.maze_hexa[row][col],
            Wall.SOUTH.value
        )
        south_wall_y = row * self._maze.cell_size + self._maze.cell_content_size + self._maze.cell_border_size
        next_y = y + self._maze.cell_content_size + step
        if not has_south_border or  next_y <= south_wall_y:
            self._ghost.position.y += step

    def _move_left(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, _ = pacman_position
        has_south_border: bool = self._maze.has_border(
            self._maze.maze_hexa[row][col],
            Wall.WEST.value
        )
        west_wall_x = col * self._maze.cell_size + self._maze.cell_border_size
        next_x = x - step
        if not has_south_border or  next_x > west_wall_x:
            self._ghost.position.x -= step

    def _move_right(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, _ = pacman_position
        has_south_border: bool = self._maze.has_border(
                self._maze.maze_hexa[row][col],
                Wall.EAST.value
        )
        east_wall_x = col * self._maze.cell_size + self._maze.cell_border_size
        next_x = x + step
        if not has_south_border or  next_x < east_wall_x:
            self._ghost.position.x += step



