import math
from typing import override, Annotated

from src.core import Engine, FrameImage, ImageType, PixelImage, PngImage, Vector2

from src.pacman.scenes.common.maze import Cell, Maze
from .living_entity import LivingEntity
from .direction import Direction

#FIXME: PACMAN MOVEMENT



#CHECK:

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
        speed: int=4,
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze
        )
        self.__right_pacman: FrameImage = self.__new_pacman(path="src/assests/frames/pacman.png")
        self.__left_pacman: FrameImage = self.__new_pacman(path="src/assests/frames/pacman_left.png", reverse=True)
        self.__left_pacman.position = self.__right_pacman.position
        self._pacman: FrameImage = self.__right_pacman
        self.__direction: Direction | None = None
        self.__maze = maze
        self.__velocity: int = self.__maze.cell_size
        self.__next_direction: Direction | None = None
        self.__is_paused: bool = False
        self.__speed: int = speed

    @override
    def update(self, elapsed_time: float) -> None:
        if not self.__is_paused:
            pacman_x, pacman_y = self.position_on_maze()
            col, row = self.__maze.x_y_to_col_row(pacman_x, pacman_y)
            cell: Cell = self.__maze.cells[row][col]
            velocity: float = self.__maze.cell_size * self.__speed * elapsed_time
            step: int = int(max(1, int(velocity)))
            self.__can_switch_direction((pacman_x, pacman_y), cell)
            match self.__direction:
                case Direction.UP:
                    self.__move_up(step, (pacman_x, pacman_y), cell)
                case Direction.DOWN:
                    self.__move_down(step, (pacman_x, pacman_y), cell)
                case Direction.LEFT:
                    self.__move_left(step, (pacman_x, pacman_y), cell)
                case Direction.RIGHT:
                    self.__move_right(step, (pacman_x, pacman_y), cell)
                case None:
                    ...
        self._pacman.update(elapsed_time)

    def change_direction(self, new_direction: Direction | None) -> None:
        if new_direction is None:
            self.__direction = new_direction
        self.__next_direction = new_direction

    def pause(self) -> None:
        self.__is_paused = True

    def run(self) -> None:
        self.__is_paused = False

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
        wall_distance: float = math.dist((x, y), (cell.x + self.__maze.cell_border_size, cell.y + self.__maze.cell_border_size))
        if (
            (self.__direction in (Direction.UP, Direction.DOWN) and self.__next_direction in (Direction.UP, Direction.DOWN))
            or (self.__direction in (Direction.LEFT, Direction.RIGHT) and self.__next_direction in (Direction.LEFT, Direction.RIGHT))
            or wall_distance == 0.
        ):
            self.__direction = self.__next_direction
            self.__change_pacman_direction(self.__direction)

    def __move_up(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        _, y = pacman_position
        north_wall_y = cell.y + self.__maze.cell_border_size
        distance_to_wall: int = y - north_wall_y
        if cell.north:
            step = max(0, min(step, distance_to_wall))
        elif self.__next_direction != Direction.UP and not self.__next_direction_wall(cell):
            distance_to_wall -= step
            step = max(0, min(step, distance_to_wall))
        print(step, self.__direction, self.__next_direction)
        self._pacman.position.y -= step

    def __move_down(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        _, y = pacman_position
        south_wall_y = cell.y + self.__maze.cell_content_size + self.__maze.cell_border_size
        distance_to_wall: int = south_wall_y - (y + self.__maze.cell_content_size)
        if cell.south:
            step = max(0, min(step, distance_to_wall))
        elif self.__next_direction != Direction.DOWN and not self.__next_direction_wall(cell):
            distance_to_wall -= step
            step = max(0, min(step, distance_to_wall))
        print(step, self.__direction, self.__next_direction)
        self._pacman.position.y += step

    def __move_left(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        x, _ = pacman_position
        west_wall_x = cell.x + self.__maze.cell_border_size
        distance_to_wall = x - west_wall_x
        if cell.west:
            step = max(0, min(step, distance_to_wall))
        elif self.__next_direction != Direction.LEFT and not self.__next_direction_wall(cell):
            distance_to_wall -= step
            step = max(0, min(step, distance_to_wall))
        print(step)
        self._pacman.position.x -= step

    def __move_right(self, step: int, pacman_position: tuple[int, int], cell: Cell) -> None:
        pacman_x, _ = pacman_position
        east_wall_x = cell.x + self.__maze.cell_content_size + self.__maze.cell_border_size
        distance_to_wall: int = east_wall_x - (pacman_x + self._size)
        if cell.east:
            step =  max(0, min(step, distance_to_wall))
        elif self.__next_direction != Direction.RIGHT and not self.__next_direction_wall(cell):
            distance_to_wall -= step
            step = max(0, min(step, distance_to_wall))
        print(step, self.__direction, self.__next_direction)
        self._pacman.position.x += step

    def __new_pacman(self, path: str, reverse: bool=False) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=int(self._size),
            height=int(self._size),
            path=path,
            time_per_frame=.1,
            position=self._position,
            frames=8,
            reverse=reverse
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

    @override
    def position(self) -> Vector2:
        return self._pacman.position

    @override
    def position_on_maze(self) -> tuple[Annotated[int, "x"], Annotated[int, "y"]]:
        """
        Get Pacman's position relative to the maze's origin.

        Calculates the coordinates by subtracting the maze's position
        from Pacman's absolute position.

        Returns:
            tuple[Annotated[int, "x"], Annotated[int, "y"]]:
                The (x, y) coordinates of Pacman relative to the maze.
        """
        return (
            int(self._pacman.position.x - self.__maze.position.x),
            int(self._pacman.position.y - self.__maze.position.y),
        )


    @property
    def direction(self) -> Direction | None:
        return self.__direction


    def __next_direction_wall(self, cell: Cell) -> bool:

        match self.__next_direction:
            case Direction.UP if cell.north:
                return True
            case Direction.DOWN if cell.south:
                return True
            case Direction.LEFT if cell.west:
                return True
            case Direction.RIGHT if cell.east:
                return True
            case _:
                return False
