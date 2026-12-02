from typing import override
from functools import lru_cache
from src.core import Engine, FrameImage, ImageType, PixelImage, PngImage, Vector2
from .entities import Entity, Direction
from .maze import Maze
from .cell import Cell
import math

TOTAL_PARTICLES = 40

class Pacman(Entity): 
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        position: tuple[int, int],
        size: int,
        speed: int=80,
        maze: Maze,
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
        )
        self.__right_pacman: FrameImage = self.__new_pacman("src/assests/frames/pacman.png")
        self.__left_pacman: FrameImage = self.__new_pacman("src/assests/frames/pacman_left.png")
        self.__left_pacman.position = self.__right_pacman.position
        self._pacman: FrameImage = self.__right_pacman
        self.__direction: Direction | None = None
        self.__maze = maze
        self.__speed: int = self.__maze.cell_size
        self.__next_direction: Direction | None = None
        self.__cell_size_on_switch_direction = self.__maze.cell_size * .3

    def update(self, elapsed_time: float) -> None:
        step: int = int(max(1, ((self.__maze.cell_size)) * elapsed_time))
        pacman_position = int(self._pacman.position.x - self._parent.position.x), int(self._pacman.position.y - self._parent.position.y)
        x, y = pacman_position
        col, row = self.__get_row_col(x, y)
        cell: Cell = self.__maze.cells[row][col]
        self.__can_switch_direction(pacman_position, cell)
        match self.__direction:
            case Direction.UP:
                self.__move_up(step, pacman_position, cell)
            case Direction.DOWN:
                self.__move_down(step, pacman_position, cell)
            case Direction.LEFT:
                self.__move_left(step, pacman_position, cell)
            case Direction.RIGHT:
                self.__move_right(step, pacman_position, cell)
            case None:
                ...
        self._pacman.update(elapsed_time)

    def change_direction(self, new_direction: Direction) -> None:
        self.__next_direction = new_direction


    @lru_cache(maxsize=128)
    def __get_row_col(self, x: int, y: int) -> tuple[int, int]:
        return int(x / self.__maze.cell_size), int(y / self.__maze.cell_size)

    def __can_switch_direction(self, pacman_position: tuple[int, int], cell: Cell) -> None:
        x, y = pacman_position
        if self.__next_direction is None or self.__next_direction == self.__direction:
            return
        has_border: bool 
        match self.__next_direction:
            case Direction.UP:
                has_border = cell.north
            case Direction.RIGHT:
                has_border = cell.east
            case Direction.LEFT:
                has_border = cell.west
            case Direction.DOWN:
                has_border = cell.south
        if has_border:
            return
        if (
            (self.__direction in (Direction.UP, Direction.DOWN) and self.__next_direction in (Direction.UP, Direction.DOWN))
            or (self.__direction in (Direction.LEFT, Direction.RIGHT) and self.__next_direction in (Direction.LEFT, Direction.RIGHT))
        ):
            self.__change_pacman_direction(self.__next_direction)
            self.__direction = self.__next_direction
            return 
        distance: float = math.dist((x, y), (cell.x, cell.y))
        if distance <= self.__cell_size_on_switch_direction:
                self.__direction = self.__next_direction
                self._pacman.position.add(x=cell.x - x, y=cell.y - y)
                self.__change_pacman_direction(self.__next_direction)

    def __move_up(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        _, y = pacman_position
        next_y = y - step
        north_border_y = cell.y + self.__maze.cell_border_size
        if not cell.north or next_y > north_border_y:
            self._pacman.position.y -= step
        else:
            self.__direction = None

    def __move_down(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        _, y = pacman_position
        south_wall_y = cell.y + self.__maze.cell_content_size + self.__maze.cell_border_size
        next_y = y + self.__maze.cell_content_size + step
        if not cell.south or  next_y < south_wall_y:
            self._pacman.position.y += step
        else:
            self.__direction = None

    def __move_left(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        x, _ = pacman_position
        west_wall_x = cell.x + self.__maze.cell_border_size
        next_x = x - step
        if not cell.west or  next_x > west_wall_x:
            self._pacman.position.x -= step
        else:
            self.__direction = None

    def __move_right(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        x, _ = pacman_position
        east_wall_x =  cell.x + self.__maze.cell_content_size + self.__maze.cell_border_size
        next_x = x + step + self.__maze.cell_content_size
        if not cell.east or  next_x < east_wall_x:
            self._pacman.position.x += step
        else:
            self.__direction = None

    @override
    def position(self) -> Vector2:
        return self._pacman.position

    @property
    def direction(self) -> Direction | None:
        return self.__direction

    def __new_pacman(self, path: str) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=int(self._size),
            height=int(self._size),
            path=path,
            time_per_frame=.1,
            position=self._position,
            frames=8,
        ).set_parent(self._parent).create()

    def __change_pacman_direction(self, direction: Direction) -> None:
        match direction:
            case Direction.DOWN:
                pass
            case Direction.UP:
                pass
            case Direction.LEFT:
                self._pacman.unmount()
                self._pacman = self.__left_pacman
                self._pacman.mount()
            case Direction.RIGHT:
                self._pacman.unmount()
                self._pacman = self.__right_pacman
                self._pacman.mount()
