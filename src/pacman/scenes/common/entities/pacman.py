import math
from .living_entity import LivingEntity
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2, ImageType
from src.pacman.scenes.common.maze import Maze
from src.enums import Direction, Wall


class Pacman(LivingEntity): 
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
            maze=maze,
            speed=speed
        )
        self._pacman: FrameImage = self.__new_pacman()
        # self._speed: int = self._maze.cell_size

    def __new_pacman(self) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=int(self._size),
            height=int(self._size),
            path="src/assests/frames/pacman.png",
            time_per_frame=.1,
            position=self._position,
            frames=8,
        ).set_parent(self._parent).create()


    def update(self, elapsed_time: float) -> None:
        # TODO: make the step dynamic
        step: int = int((self._speed) * elapsed_time) + self.SPEED
        pacman_position = int(self._pacman.position.x - self._parent.position.x), int(self._pacman.position.y - self._parent.position.y)
        x, y = pacman_position
        col = int(x / self._maze.cell_size)
        row = int(y / self._maze.cell_size)
        self.__can_switch_direction(pacman_position, col, row)
        match self._direction:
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
        self._next_direction = new_direction

    @property
    def pacman_cell(self) -> tuple[int, int]:
        pacman_position = int(self._pacman.position.x - self._parent.position.x), int(self._pacman.position.y - self._parent.position.y)
        col = int(pacman_position[0] / self._maze.cell_size)
        row = int(pacman_position[1] / self._maze.cell_size)
        return row, col

    def __can_switch_direction(self, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, y = pacman_position
        if self._next_direction is None or self._next_direction == self._direction:
            return
        has_border: bool = self._maze.has_border(
            self._maze.maze_hexa[row][col],
            self._next_direction.value
        )
        if has_border:
            return
        cell_x, cell_y = (
            col * self._maze.cell_size + self._maze.cell_border_size,
            row * self._maze.cell_size + self._maze.cell_border_size,
        )
        print("x:", x / self._maze.cell_size, y / self._maze.cell_size)
        print("y:", cell_x / self._maze.cell_size, cell_y / self._maze.cell_size)
        print("ok:", self._maze.maze_hexa[row][col])
        distance: float = math.dist((int(x), int(y)), (int(cell_x), int(cell_y)))
        if int(distance) <= self.MIN_DISTANCE:
            # TODO: Correct pacman position based on direction
            self._direction = self._next_direction

    def __move_up(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        _, y = pacman_position
        next_y = y - step
        north_border_y = row * self._maze.cell_size + self._maze.cell_border_size
        has_north_wall = self._maze.has_border(
            self._maze.maze_hexa[row][col],
            Wall.NORTH.value
        )
        if not has_north_wall or next_y > north_border_y:
            self._pacman.position.add(x=0.0, y=-step)

    def __move_down(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        _, y = pacman_position
        has_south_border: bool = self._maze.has_border(
            self._maze.maze_hexa[row][col],
            Wall.SOUTH.value
        )
        south_wall_y = row * self._maze.cell_size + self._maze.cell_content_size + self._maze.cell_border_size
        next_y = y + self._maze.cell_content_size + step
        if not has_south_border or  next_y <= south_wall_y:
            self._pacman.position.add(x=0, y=step)

    def __move_left(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, _ = pacman_position
        has_south_border: bool = self._maze.has_border(
            self._maze.maze_hexa[row][col],
            Wall.WEST.value
        )
        west_wall_x = col * self._maze.cell_size + self._maze.cell_border_size
        next_x = x - step
        if not has_south_border or  next_x > west_wall_x:
            self._pacman.position.add(x=-step, y=.0)

    def __move_right(self, step: int, pacman_position: tuple[int, int], col: int, row: int) -> None:
        x, _ = pacman_position
        has_south_border: bool = self._maze.has_border(
                self._maze.maze_hexa[row][col],
                Wall.EAST.value
        )
        east_wall_x = col * self._maze.cell_size + self._maze.cell_border_size
        next_x = x + step
        if not has_south_border or  next_x < east_wall_x:
            self._pacman.position.add(x=step, y=.0)

    @property
    def position(self) -> Vector2:
        return self._pacman.position
