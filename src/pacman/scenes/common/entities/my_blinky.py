from enum import Enum, auto
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2, ImageType
from src.pacman.scenes.common.maze import Maze, Cell
from .living_entity import LivingEntity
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
        target_position: Vector2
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
        self.__time_passed_from_last_shortest_path: float = 0.
        self.__half_cell_size: float = self._maze.cell_size / 2
        self.__target_position: Vector2 = target_position
        self.__state: GhostState = GhostState.CHASING
        self.__running_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/greenGhost.png")
        self.__chasing_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/blinky.png")
        self.__ghost: FrameImage = self.__chasing_ghost
        self.__target_cell: Cell | None = self.__get_taget_cell()
        self.__speed: float = self._maze.cell_size * 0.01

    def __new_ghost(self, path: str) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=self._size,
            height=self._size,
            frames=8,
            time_per_frame=.1,
            path=path,
            position=self._position
        ).set_parent(self._parent).create()


    @override
    def update(self) -> None:
        if self.__target_cell is None:
            return
        target_current_cells_distance: float = self.__distance_between_two_cell(self.__current_cell(), self.__target_cell)
        if target_current_cells_distance == 0.:
            self.__target_cell = self.__get_taget_cell()
        if self.__target_cell:
            direction: Direction | None = self.__get_direction_between_two_cell(self.__current_cell(), self.__target_cell)
            self._advance(direction)


    def render(self) -> None:
        self.__ghost.render()

    def __distance_between_two_cell(self, cell_one: Cell, cell_two: Cell) -> float:
        cell_one_center_x, cell_one_center_y = cell_one.x + self.__half_cell_size, cell_two.x + self.__half_cell_size
        cell_two_center_x, cell_two_center_y = cell_one.x + self.__half_cell_size, cell_two.x + self.__half_cell_size
        distance: float = math.dist([cell_one_center_x, cell_one_center_y], [cell_two_center_x, cell_two_center_y])
        return distance

    def __get_direction_between_two_cell(self, current_cell: Cell, target_cell: Cell) -> Direction | None:
        dx: int = current_cell.col - target_cell.col
        dy: int = current_cell.row - target_cell.row
        if dx < 0 and dy == 0:
            return Direction.RIGHT
        elif dx > 0 and dy == 0:
            return Direction.LEFT
        elif dy < 0 and dx == 0:
            return Direction.DOWN
        elif dy > 0 and dx == 0:
            return Direction.UP
        return None

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return 0, 0

    def direction(self) -> Direction | None:
        return self._direction

    def delete(self) -> None:
        pass

    def _advance(self, direction: Direction | None) -> None:
        match direction:
            case Direction.UP:
                self.__chasing_ghost.position.y -= self.__speed
                self.__chasing_ghost.position.y -= self.__speed
            case Direction.DOWN:
                self.__running_ghost.position.y += self.__speed
                self.__chasing_ghost.position.y += self.__speed
            case Direction.LEFT:
                self.__running_ghost.position.x -= self.__speed
                self.__chasing_ghost.position.x -= self.__speed
            case Direction.RIGHT:
                self.__chasing_ghost.position.x += self.__speed
                self.__running_ghost.position.x += self.__speed
            case None:
                ...

    def change_state(self, state: GhostState) -> None:
        match state:
            case GhostState.RUNNING:
                self.__ghost = self.__running_ghost
            case GhostState.CHASING:
                self.__ghost = self.__chasing_ghost

    def __get_taget_cell(self) -> Cell | None:
        condidates_cell: list[tuple[Cell, float]] = list()
        pacman_col, pacman_row = self._maze.x_y_to_col_row(
            int(self.__target_position.x - self._maze.position.x),
            int(self.__target_position.y - self._maze.position.y)
        )
        print(pacman_col, pacman_row)
        possible_cells: list[Cell] = self.__get_possible_target_cells(self.__current_cell().row, self.__current_cell().col)
        if not possible_cells:
            return None
        for target_cell in possible_cells:
            distance: float = self.__distance_between_two_cell(self._maze.cells[pacman_row][pacman_col], target_cell)
            condidates_cell.append((target_cell, distance))
        condidates_cell.sort(key=lambda item: item[1])

        for cell, d in condidates_cell:
            print(cell.col, cell.row, d, end="|")
        print()

        match self.__state:
            case GhostState.RUNNING:
                target_cell, _ = condidates_cell[-1]
            case GhostState.CHASING:
                target_cell, _ = condidates_cell[0]
        return target_cell

    def __get_possible_target_cells(self, row: int, col: int) -> list[Cell]:
        possible_target_cells: list[Cell] = list()
        target_cell: Cell
        if col > 0:
            target_cell = self._maze.cells[row][col - 1]
            if not target_cell.west and not target_cell.is_42_cell:
                possible_target_cells.append(self._maze.cells[row][col - 1])
        if col < self._maze.total_cols - 1: 
            target_cell = self._maze.cells[row][col + 1]
            if not target_cell.west and not target_cell.is_42_cell and target_cell is not self.__current_cell:
                possible_target_cells.append(self._maze.cells[row][col + 1])
        if row > 0:
            target_cell = self._maze.cells[row - 1][col]
            if not target_cell.north and not target_cell.is_42_cell:
                possible_target_cells.append(self._maze.cells[row - 1][col])
        if col < self._maze.total_rows - 1:
            target_cell = self._maze.cells[row + 1][col]
            if not target_cell.south and not target_cell.is_42_cell:
                possible_target_cells.append(self._maze.cells[row - 1][col])
        return possible_target_cells

    @override
    def position(self) -> Vector2:
        x, y = self._position
        return Vector2(x=x, y=y)

    def __current_cell(self) -> Cell:
        x, y = self.__ghost.position.x - self._maze.position.x, self.__ghost.position.y - self._maze.position.x
        col, row = self._maze.x_y_to_col_row(x=int(x), y=int(y))
        current_cell: Cell = self._maze.cells[row][col]
        return current_cell

    def set_position(self, x: int, y: int) -> None:
        self.__running_ghost.position.x = x + self._maze.position.x
        self.__chasing_ghost.position.y = y + self._maze.position.x
