from typing import override
import math
from enum import Enum, auto

from src.core import Engine, FrameImage, ImageType, PixelImage, PngImage, Vector2

from src.pacman.scenes.common.maze import Cell, Maze

from .living_entity import LivingEntity
from .direction import Direction


class PacmanState(Enum):
    NORMAL = auto()
    RUNNING = auto()

    RESPAWN = auto()
    EATEN_SUPER_PACGUM = auto()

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
        self.__water_splash: FrameImage = self.__new_water_splash()
        self.__pacman_right: FrameImage = self.__new_pacman("src/assests/frames/pacman.png")
        self.__pacman_down: FrameImage = self.__new_pacman("src/assests/frames/pacman_down.png")
        self.__pacman_left: FrameImage = self.__new_pacman("src/assests/frames/pacman_left.png", reverse=True)
        self.__pacman_up: FrameImage = self.__new_pacman("src/assests/frames/pacman_up.png")
        self._pacman: FrameImage = self.__pacman_left
        self.__direction: Direction | None = None
        self.__next_direction: Direction | None = None
        self.__is_paused = False

        self.__pacman_state: PacmanState = PacmanState.RUNNING
        self.__can_eat_ghosts: bool = False

    def __new_water_splash(self) -> FrameImage:
        x, y = self._position
        water_splash: FrameImage = self._engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=int(self._size * 1.2),
                height=int(self._size * 1.2),
                frames=10,
                position=(x, y),
                path="src/assests/frames/Dust_02.png",
                time_per_frame=.1
        ).set_parent(self._parent).to_center().create()
        return water_splash

    @override
    def update(self) -> None:
        pacman_x, pacman_y = self.position_on_maze()
        cell: Cell = self.__get_current_cell(pacman_x, pacman_y)
        self.__try_change_direction(pacman_x, pacman_y, cell)
        speed: float = self.__maze.cell_size * .023
        self.__advance(speed, pacman_x, pacman_y, cell)

    def render(self) -> None:
        self._pacman.render()

    def __try_change_direction(self, x: int, y: int, cell: Cell) -> None:
        if  self.__next_direction is None or self.__next_direction == self.__direction or self.__is_wall(cell, self.__next_direction):
            return
        elif (
            self.__direction in (Direction.UP, Direction.DOWN) and self.__next_direction in (Direction.UP, Direction.DOWN)
            or self.__direction in (Direction.LEFT, Direction.RIGHT) and self.__next_direction in (Direction.LEFT, Direction.RIGHT)
        ):
            self.__direction = self.__next_direction
            self.__change_pacman_direction(self.__direction)
            self.__change_dust_position()
        else:
            center_x = cell.x + self.__maze.cell_border_size + self.__maze.cell_content_size / 2
            center_y = cell.y + self.__maze.cell_border_size + self.__maze.cell_content_size / 2
            distance: float = math.dist((center_x, center_y), (x + self._size / 2,  y + self._size / 2))
            if distance == 0.:
                self.__direction = self.__next_direction
                self.__change_pacman_direction(self.__direction)
                self.__change_dust_position()

    def __change_dust_position(self) -> None:
        pacman_x, pacman_y = self._pacman.position.x, self._pacman.position.y
        offset: int = int(self._size * 0.8)
        match self.__direction:
            case Direction.UP:
                self.__water_splash.position.y = pacman_y - offset
                self.__water_splash.position.x = pacman_x
            case Direction.DOWN:
                self.__water_splash.position.y = pacman_y + offset
                self.__water_splash.position.x = pacman_x
            case Direction.LEFT:
                self.__water_splash.position.x = pacman_x - offset
                self.__water_splash.position.y = pacman_y
            case Direction.RIGHT:
                self.__water_splash.position.x = pacman_x + offset
                self.__water_splash.position.y = pacman_y
            case _:
                self.__water_splash.position.y = pacman_x
                self.__water_splash.position.x = pacman_y

    def __advance( self, step: float, x: int, y: int, cell: Cell) -> None:
        match self.__direction:
            case Direction.UP:
                if cell.north or (self.__next_direction and self.__next_direction != Direction.UP and not self.__is_wall(cell, self.__next_direction)):
                    north_wall_y = cell.y + self.__maze.cell_border_size
                    distance_to_wall = y - north_wall_y
                    step = min(step, abs(distance_to_wall))
                self._pacman.position.y -= step
                self.__water_splash.position.y -= step
            case Direction.DOWN:
                if cell.south or (self.__next_direction and self.__next_direction != Direction.DOWN and not self.__is_wall(cell, self.__next_direction)):
                    south_border_y = cell.y + self.__maze.cell_border_size + self.__maze.cell_content_size
                    distance_to_wall = south_border_y - (y + self._size)
                    step = min(step, abs(distance_to_wall))
                self._pacman.position.y += step
                self.__water_splash.position.y += step
            case Direction.LEFT:
                if cell.west or (self.__next_direction and self.__next_direction != Direction.LEFT and not self.__is_wall(cell, self.__next_direction)):
                    west_wall_x: int = cell.x + self.__maze.cell_border_size
                    distance_to_wall = x - west_wall_x
                    step = min(step, abs(distance_to_wall))

                self._pacman.position.x -= step
                self.__water_splash.position.x -= step
            case Direction.RIGHT:
                if cell.east or (self.__next_direction and self.__next_direction != Direction.RIGHT and not self.__is_wall(cell, self.__next_direction)):
                    right_border_x = cell.x + self.__maze.cell_border_size + self._size
                    distance_to_wall = right_border_x - (x + self._size)
                    step = min(step, abs(distance_to_wall))
                self.__water_splash.position.x += step
                self._pacman.position.x += step
            case None:
                ...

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


    def __new_pacman(self, path: str, reverse: bool = False) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=self._size,
            height=self._size,
            path=path,
            time_per_frame=0.15,
            position=self._position,
            frames=8,
            reverse=reverse,
        ).set_parent(self._parent).create()

    def __change_pacman_direction(self, direction: Direction) -> None:
        target: FrameImage
        match direction:
            case Direction.LEFT:
                target = self.__pacman_left
            case Direction.RIGHT:
                target = self.__pacman_right
            case Direction.UP:
                target = self.__pacman_up
            case Direction.DOWN:
                target = self.__pacman_down
        if target is self._pacman:
            return
        target.position.x = self._pacman.position.x
        target.position.y = self._pacman.position.y
        self._pacman.unmount()
        self._pacman = target
        self._pacman.mount()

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

    def set_position(self, x: int, y: int) -> None:
        self._pacman.position.x = x + self.__maze.position.x
        self._pacman.position.y = y + self.__maze.position.y
        for pacman in (self.__pacman_left, self.__pacman_right, self.__pacman_up, self.__pacman_down):
            pacman.position.x = self._pacman.position.x
            pacman.position.y = self._pacman.position.y

    def delete(self) -> None:
        self._pacman.delete()
        self.__pacman_right.delete()
        self.__pacman_left.delete()
        self.__pacman_down.delete()
        self.__pacman_up.delete()
    
    @property
    def state(self) -> PacmanState:
        return self.__pacman_state

    def change_state(self, new_state: PacmanState) -> None:
        self.__pacman_state = new_state

    def mount(self) -> None:
        for pacman in (self.__pacman_right, self.__pacman_down, self.__pacman_left, self.__pacman_up):
            pacman.mount()

    def unmount(self) -> None:
        for pacman in (self.__pacman_right, self.__pacman_down, self.__pacman_left, self.__pacman_up):
            pacman.unmount()

    @property
    def can_eat_ghosts(self) -> bool:
        return self.__can_eat_ghosts
