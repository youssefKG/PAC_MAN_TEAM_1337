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
        self.__state: GhostState = GhostState.CHASING
        self.__running_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/GreenGhost.png")
        self.__chasing_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/blinky.png")
        self.__ghost: FrameImage = self.__chasing_ghost
        self.__target_cell: Cell | None = self.__get_taget_cell()
        self.__half_cell_size: float = self._maze.cell_size / 2
        self.__speed: float = self._maze.cell_size * 0.2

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
        target_current_cells_distance: float = self.__distance_between_two_cell(self.__current_cell, self.__target_cell)
        if target_current_cells_distance == 0.:
            self.__target_cell = self.__get_taget_cell()

    def render(self) -> None:
        self.__ghost.render()
        pass

    def __distance_between_two_cell(self, cell_one: Cell, cell_two: Cell) -> float:
        cell_one_center_x, cell_one_center_y = cell_one.x + self.__half_cell_size, cell_two.x + self.__half_cell_size
        cell_two_center_x, cell_two_center_y = cell_one.x + self.__half_cell_size, cell_two.x + self.__half_cell_size
        distance: float = math.dist([cell_one_center_x, cell_one_center_y], [cell_two_center_x, cell_two_center_y])
        return distance

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return 0, 0

    def direction(self) -> Direction | None:
        return self._direction

    def delete(self) -> None:
        pass

    def _advance(self, direction: Direction) -> None:
        match direction:
            case Direction.UP:
                self.__ghost.position.y -= self.__speed
            case Direction.DOWN:
                self.__ghost.position.y += self.__speed
            case Direction.LEFT:
                self.__ghost.position.y -= self.__speed
            case Direction.RIGHT:
                self.__ghost.position.y += self.__speed

    def __get_taget_cell(self) -> Cell | None:
        condidates_cell: list[tuple[Cell, float]] = list()
        current_cell = self.__current_cell
        possible_cells: list[Cell] = self.__get_possible_target_cells(current_cell.row, current_cell.col)
        if not possible_cells:
            return None
        for target_cell in possible_cells:
            distance: float = self.__distance_between_two_cell(current_cell, target_cell)
            condidates_cell.append((target_cell, distance))
        condidates_cell.sort(key=lambda item: item[1])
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
            if not target_cell.west and not target_cell.is_42_cell:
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

    @property
    def __current_cell(self) -> Cell:
        x, y = self._position
        col, row = self._maze.x_y_to_col_row(x=x, y=y)
        current_cell: Cell = self._maze.cells[row][col]
        return current_cell
