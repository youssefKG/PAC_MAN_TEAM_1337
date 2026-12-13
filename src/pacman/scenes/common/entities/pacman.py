from typing import override
import math

from src.core import Engine, FrameImage, ImageType, PixelImage, PngImage, Vector2

from src.pacman.scenes.common.maze import Cell, Maze

from .living_entity import LivingEntity
from .direction import Direction


class Pacman(LivingEntity):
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
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
        )
        self.__maze = maze
        self.__speed = speed
        self.__right_pacman = self.__new_pacman("src/assests/frames/pacman.png")
        self.__left_pacman = self.__new_pacman("src/assests/frames/pacman_left.png", reverse=True)
        self._pacman: FrameImage = self.__right_pacman
        self.__direction: Direction | None = None
        self.__next_direction: Direction | None = None
        self.__is_paused = False

    @override
    def update(self, elapsed_time: float) -> None:
        if self.__is_paused or elapsed_time <= 0:
            return
        remaining: float = (
            self.__maze.cell_size * self.__speed * elapsed_time
        )
        while remaining > 0:
            pacman_x, pacman_y = self.position_on_maze()
            cell: Cell = self.__get_current_cell(pacman_x, pacman_y)
            self.__can_change_direction(pacman_x, pacman_y, cell)
            step = min(remaining, 1.0)
            moved = self.__move(step, pacman_x, pacman_y, cell)
            if not moved:
                break
            remaining -= step
        self._pacman.update(elapsed_time)


    def __can_change_direction(
        self,
        x: int,
        y: int,
        cell: Cell,
    ) -> None:
        if  self.__next_direction is None or self.__next_direction == self.__direction:
            return
        if self.__is_wall(cell, self.__next_direction):
            return
        if self.__direction in (Direction.UP, Direction.DOWN) and self.__next_direction in (Direction.UP, Direction.DOWN) or self.__direction in (Direction.LEFT, Direction.RIGHT) and self.__next_direction in (Direction.LEFT, Direction.RIGHT):
            self.__direction = self.__next_direction
            self.__change_pacman_direction(self.__direction)
            return
        center_x = cell.x + self.__maze.cell_border_size + self.__maze.cell_content_size / 2
        center_y = cell.y + self.__maze.cell_border_size + self.__maze.cell_content_size / 2
        distance: float = math.dist((center_x, center_y), (x + self._size / 2,  y + self._size / 2))
        if distance == 0.:
            self.__direction = self.__next_direction
            self.__change_pacman_direction(self.__direction)

    def __move(
        self,
        step: float,
        x: int,
        y: int,
        cell: Cell,
    ) -> bool:
        border = self.__maze.cell_border_size
        content = self.__maze.cell_content_size
        left = cell.x + border
        right = left + content
        top = cell.y + border
        bottom = top + content
        direction = self.__direction
        match direction:
            case Direction.UP:
                if cell.north:
                    distance = y - top
                    step = min(step, max(0.0, distance))
                self._pacman.position.y -= step
            case Direction.DOWN:
                if cell.south:
                    distance = bottom - (y + self._size)
                    step = min(step, max(0.0, distance))
                self._pacman.position.y += step
            case Direction.LEFT:
                if cell.west:
                    distance = x - left
                    step = min(step, max(0.0, distance))

                self._pacman.position.x -= step
            case Direction.RIGHT:
                if cell.east:
                    distance = right - (x + self._size)
                    step = min(step, max(0.0, distance))
                self._pacman.position.x += step
            case None:
                return False
        return step > 0

    def __is_wall(self, cell: Cell, direction: Direction) -> bool:
        match direction:
            case Direction.UP:
                return cell.north
            case Direction.DOWN:
                return cell.south
            case Direction.LEFT:
                return cell.west
            case Direction.RIGHT:
                return cell.east

    def __get_current_cell(self, x: int, y: int) -> Cell:
        center_x: float = x + self._size / 2
        center_y: float = y + self._size / 2
        col, row = self.__maze.x_y_to_col_row(int(center_x), int(center_y))
        return self.__maze.cells[row][col]


    def __new_pacman(
        self,
        path: str,
        reverse: bool = False,
    ) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=self._size,
            height=self._size,
            path=path,
            time_per_frame=0.1,
            position=self._position,
            frames=8,
            reverse=reverse,
        ).set_parent(self._parent).create()

    def __change_pacman_direction(self, direction: Direction) -> None:
        target: FrameImage
        match direction:
            case Direction.LEFT:
                target = self.__left_pacman
            case Direction.RIGHT:
                target = self.__right_pacman
            case Direction.UP:
                return
            case Direction.DOWN:
                return
        if target is self._pacman:
            return
        target.position.x = self._pacman.position.x
        target.position.y = self._pacman.position.y
        self._pacman.unmount()
        self._pacman = target
        self._pacman.mount()

    def pause(self) -> None:
        self.__is_paused = True

    def run(self) -> None:
        self.__is_paused = False

    @property
    def direction(self) -> Direction | None:
        return self.__direction

    @override
    def position(self) -> Vector2:
        return self._pacman.position

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return (
            int(self._pacman.position.x - self.__maze.position.x),
            int(self._pacman.position.y - self.__maze.position.y),
        )

    def change_direction(self, direction: Direction | None) -> None:
        self.__next_direction = direction
