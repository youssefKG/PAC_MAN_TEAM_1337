from typing import override
from src.core import Engine, FrameImage, ImageType, PixelImage, PngImage, Vector2
from .entities import Entity, Direction
from .maze import Maze, Wall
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
        self.__cell_size_on_switch_direction = self.__maze.cell_size * .2

    def update(self, elapsed_time: float) -> None:
        step: int = int(max(1, ((self.__maze.cell_size)) * elapsed_time + 3))
        pacman_position = int(self._pacman.position.x - self._parent.position.x), int(self._pacman.position.y - self._parent.position.y)
        x, y = pacman_position
        col = int(x / self.__maze.cell_size)
        row = int(y / self.__maze.cell_size)
        self.__can_switch_direction(pacman_position, col, row)
        match self.__direction:
            case Direction.UP:
                self.__move_up(step, pacman_position, col, row)
            case Direction.DOWN:
                self.__move_down(step, pacman_position, col, row)
            case Direction.LEFT:
                self.__move_left(step, pacman_position, col, row)
            case Direction.RIGHT:
                self.__move_right(step, pacman_position, col, row)
            case None:
                ...
        self._pacman.update(elapsed_time)

    def change_direction(self, new_direction: Direction) -> None:
        self.__next_direction = new_direction

    def __can_switch_direction(self, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, y = pacman_position
        if self.__next_direction is None or self.__next_direction == self.__direction:
            return
        has_border: bool = self.__maze.has_border(
            self.__maze.maze_hexa[row][col],
            self.__next_direction.value
        )
        if has_border:
            return
        cell_x, cell_y = (
            col * self.__maze.cell_size + self.__maze.cell_border_size,
            row * self.__maze.cell_size + self.__maze.cell_border_size,
        )
        distance: float = math.dist((int(x), int(y)), (int(cell_x), int(cell_y)))
        if (
            (self.__direction in (Direction.UP, Direction.DOWN) and self.__next_direction in (Direction.UP, Direction.DOWN))
            or (self.__direction in (Direction.LEFT, Direction.RIGHT) and self.__next_direction in (Direction.LEFT, Direction.RIGHT))
        ):
            self.__change_pacman_direction(self.__next_direction)
            self.__direction = self.__next_direction
        elif distance <= self.__cell_size_on_switch_direction:
                self.__direction = self.__next_direction
                self._pacman.position.add(x=cell_x - x, y=cell_y - y)
                self.__change_pacman_direction(self.__next_direction)

    def __move_up(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        _, y = pacman_position
        next_y = y - step
        north_border_y = row * self.__maze.cell_size + self.__maze.cell_border_size
        has_north_wall = self.__maze.has_border(
            self.__maze.maze_hexa[row][col],
            Wall.NORTH.value
        )
        if not has_north_wall or next_y > north_border_y:
            self._pacman.position.y -= step
        else:
            self.__direction = None

    def __move_down(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        _, y = pacman_position
        has_south_border: bool = self.__maze.has_border(
            self.__maze.maze_hexa[row][col],
            Wall.SOUTH.value
        )
        south_wall_y = row * self.__maze.cell_size + self.__maze.cell_content_size + self.__maze.cell_border_size
        next_y = y + self.__maze.cell_content_size + step
        if not has_south_border or  next_y < south_wall_y:
            self._pacman.position.y += step
        else:
            self.__direction = None

    def __move_left(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, _ = pacman_position
        has_south_border: bool = self.__maze.has_border(
            self.__maze.maze_hexa[row][col],
            Wall.WEST.value
        )
        west_wall_x = col * self.__maze.cell_size + self.__maze.cell_border_size
        next_x = x - step
        if not has_south_border or  next_x > west_wall_x:
            self._pacman.position.x -= step
        else:
            self.__direction = None

    def __move_right(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, _ = pacman_position
        has_south_border: bool = self.__maze.has_border(
                self.__maze.maze_hexa[row][col],
                Wall.EAST.value
        )
        east_wall_x = col * self.__maze.cell_size + self.__maze.cell_content_size + self.__maze.cell_border_size
        next_x = x + step + self.__maze.cell_content_size
        if not has_south_border or  next_x < east_wall_x:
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
