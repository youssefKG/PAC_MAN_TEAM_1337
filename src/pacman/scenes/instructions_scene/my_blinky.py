from enum import Enum, auto
from src.core import (
    Engine,
    PixelImage,
    PngImage,
    FrameImage,
    Vector2,
    ImageType,
)
from src.pacman.scenes.common.maze import Maze, Cell
from src.pacman.scenes.common.entities.living_entity import LivingEntity
from typing import override, final
from src.enums import Direction
import math


class GhostState(Enum):
    RUNNING = auto()
    CHASING = auto()


@final
class Blinky(LivingEntity):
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
        target_position: Vector2,
    ) -> None:
        self._path: str = "src/assests/frames/blinky.png"
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed,
        )
        self.__speed: float = self._maze.cell_content_size * 0.008
        self.__half_cell_size: float = self._maze.cell_size / 2
        self.__target_position: Vector2 = target_position
        self.__state: GhostState = GhostState.CHASING
        self.__running_ghost: FrameImage = self.__new_ghost(
            path="src/assests/frames/greenGhost.png"
        )
        self.__chasing_ghost: FrameImage = self.__new_ghost(
            path="src/assests/frames/blinky.png"
        )
        self.__ghost: FrameImage = self.__chasing_ghost
        self.__previous_cell: Cell | None = None
        self.__target_cell: Cell = self.__get_target_cell()
        self._direction: Direction | None = (
            self.__get_direction_between_two_cell()
        )

    def __new_ghost(self, path: str) -> FrameImage:
        return (
            self._engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=self._size,
                height=self._size,
                frames=8,
                time_per_frame=0.1,
                path=path,
                position=self._position,
            )
            .set_parent(self._parent)
            .create()
        )

    def __is_target_reached(self) -> bool:
        ghost_center_x, ghost_center_y = self.__ghost_center()
        target_x, target_y = self.__center_cell_coordinates(self.__target_cell)
        distance = math.dist(
            (ghost_center_x, ghost_center_y), (target_x, target_y)
        )
        return distance <= self.__speed

    @override
    def update(self) -> None:
        is_target_reached = self.__is_target_reached()
        if is_target_reached:
            target_x, target_y = self.__center_cell_coordinates(
                self.__target_cell
            )
            self.set_position(
                target_x - self._size / 2, target_y - self._size / 2
            )
        self._advance()

    def render(self) -> None:
        self.__ghost.render()

    def __get_direction_between_two_cell(self) -> Direction | None:
        ghost_center_x, ghost_center_y = self.__ghost_center()
        target_center_x, target_center_y = self.__center_cell_coordinates(
            self.__target_cell
        )
        dx: float = ghost_center_x - target_center_x
        dy: float = ghost_center_y - target_center_y
        is_close_x: bool = math.isclose(dx, 0.0, abs_tol=0.0001)
        is_close_y: bool = math.isclose(dy, 0.0, abs_tol=0.0001)
        if dx < 0.0 and is_close_y and not self.__target_cell.west:
            return Direction.RIGHT
        if dx > 0.0 and is_close_y and not self.__target_cell.east:
            return Direction.LEFT
        if dy < 0.0 and is_close_x and not self.__target_cell.north:
            return Direction.DOWN
        if dy > 0 and is_close_x and not self.__target_cell.south:
            return Direction.UP
        return None

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return (
            int(self.__ghost.position.x - self._maze.position.x),
            int(self.__ghost.position.y - self._maze.position.y),
        )

    def direction(self) -> Direction | None:
        return self._direction

    def delete(self) -> None:
        self.__running_ghost.delete()
        self.__chasing_ghost.delete()

    def mount(self) -> None:
        self.__ghost.mount()

    def unmount(self) -> None:
        self.__ghost.unmount()

    def __ghost_center(self) -> tuple[float, float]:
        return (
            self.__ghost.position.x - self._maze.position.x + self._size / 2,
            self.__ghost.position.y - self._maze.position.y + self._size / 2,
        )

    def _advance(self) -> None:
        dx: float
        dy: float
        match self._direction:
            case Direction.UP:
                dx, dy = 0.0, -self.__speed
            case Direction.DOWN:
                dx, dy = 0.0, self.__speed
            case Direction.LEFT:
                dx, dy = -self.__speed, 0.0
            case Direction.RIGHT:
                dx, dy = self.__speed, 0.0
            case _:
                dx, dy = 0.0, 0.0
        for ghost in (self.__running_ghost, self.__chasing_ghost):
            ghost.position.x += dx
            ghost.position.y += dy

    def change_state(self, state: GhostState) -> None:
        match state:
            case GhostState.RUNNING:
                self.__chasing_ghost.unmount()
                self.__ghost = self.__running_ghost
            case GhostState.CHASING:
                self.__running_ghost.unmount()
                self.__ghost = self.__chasing_ghost
        self.__state = state
        self.__ghost.mount()

    def __get_target_cell(self) -> Cell:
        condidates_cell: list[tuple[Cell, float]] = list()
        possible_cells: list[Cell] = self.__get_possible_target_cells()
        if len(possible_cells) == 0:
            return self.__current_cell()
        pacman_center_x, pacman_center_y = (
            self.__target_position.x - self._maze.position.x + self._size / 2,
            self.__target_position.y - self._maze.position.y + self._size / 2,
        )
        if len(possible_cells) > 1 and self.__previous_cell is not None:
            possible_cells = [
                cell
                for cell in possible_cells
                if (cell.col, cell.row)
                != (self.__previous_cell.col, self.__previous_cell.row)
            ]
        for target_cell in possible_cells:
            target_cell_center_x, target_cell_center_y = (
                self.__center_cell_coordinates(target_cell)
            )
            distance: float = math.dist(
                (pacman_center_x, pacman_center_y),
                (target_cell_center_x, target_cell_center_y),
            )
            condidates_cell.append((target_cell, distance))
        condidates_cell.sort(key=lambda item: item[1])
        self.__previous_cell = self.__current_cell()
        match self.__state:
            case GhostState.RUNNING:
                return condidates_cell[-1][0]
            case GhostState.CHASING:
                return condidates_cell[0][0]

    def __center_cell_coordinates(self, cell: Cell) -> tuple[float, float]:
        center_x, center_y = (
            cell.x + self.__half_cell_size,
            cell.y + self.__half_cell_size,
        )
        return center_x, center_y

    def __get_possible_target_cells(self) -> list[Cell]:
        current_cell: Cell = self.__current_cell()
        col, row = current_cell.col, current_cell.row
        possible_target_cells: list[Cell] = list()
        target_cell: Cell
        if col > 0:
            target_cell = self._maze.cells[row][col - 1]
            if not target_cell.east and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)

        if col < self._maze.total_cols - 1:
            target_cell = self._maze.cells[row][col + 1]

            if not target_cell.west and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)

        if row > 0:
            target_cell = self._maze.cells[row - 1][col]

            if not target_cell.south and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)

        if row < self._maze.total_rows - 1:
            target_cell = self._maze.cells[row + 1][col]

            if not target_cell.north and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)
        return possible_target_cells

    @override
    def position(self) -> Vector2:
        return self.__ghost.position

    def __current_cell(self) -> Cell:
        x, y = self.__ghost_center()
        col, row = self._maze.x_y_to_col_row(x=int(x), y=int(y))
        current_cell: Cell = self._maze.cells[row][col]
        return current_cell

    def set_position(self, x: float, y: float) -> None:
        temp_x: float = self._maze.position.x + x
        temp_y: float = self._maze.position.y + y

        for ghost in (
            self.__running_ghost,
            self.__chasing_ghost,
        ):
            ghost.position.x = temp_x
            ghost.position.y = temp_y
        self.__target_cell = self.__get_target_cell()
        self._direction = self.__get_direction_between_two_cell()
