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
        self.__half_cell_size: float = self._maze.cell_size / 2
        self.__target_position: Vector2 = target_position
        self.__state: GhostState = GhostState.CHASING
        self.__running_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/greenGhost.png")
        self.__chasing_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/blinky.png")
        self.__ghost: FrameImage = self.__chasing_ghost
        self.__previous_cells: list[tuple[int, int]] = list()
        self.__target_cell: Cell = self.__get_taget_cell()
        self.__speed: float = 1
        self.__direction: Direction = self.__get_direction_between_two_cell()
        print(self.__direction, self.__target_cell)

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
        ghost_center_x, ghost_center_y = int(self.__ghost.position.x - self._maze.position.x + self._size / 2), int(self.__ghost.position.y - self._maze.position.y + self._size /2)
        target_cell_center_x, target_cell_center_y = int(self.__target_cell.x + self.__half_cell_size), int(self.__target_cell.y + self.__half_cell_size)
        target_current_cells_distance: float = math.dist([ghost_center_x, ghost_center_y], [target_cell_center_x, target_cell_center_y])
        if target_current_cells_distance < 1.:
            self.__target_cell = self.__get_taget_cell()
            print(target_current_cells_distance, self.__target_cell, self.__direction)
            self.__direction = self.__get_direction_between_two_cell()
        self._advance()

    def render(self) -> None:
        self.__ghost.render()

    def __get_direction_between_two_cell(self) -> Direction:
        current_cell: Cell = self.__current_cell()
        dx: int = current_cell.x - self.__target_cell.x
        dy: int = current_cell.y - self.__target_cell.y
        if dx < 0 and not self.__target_cell.east:
            return Direction.RIGHT
        elif dx > 0 and not self.__target_cell.west:
            return Direction.LEFT
        elif dy < 0 and not self.__target_cell.south:
            return Direction.DOWN
        # elif dy > 0  and not self.__target_cell.north:
        else:
            return Direction.UP

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return 0, 0

    def direction(self) -> Direction | None:
        return self._direction

    def delete(self) -> None:
        pass

    def _advance(self) -> None:
        match self.__direction:
            case Direction.UP:
                self.__running_ghost.position.y -= self.__speed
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
                self.__chasing_ghost.unmount()
                self.__ghost = self.__running_ghost
            case GhostState.CHASING:
                self.__running_ghost.unmount()
                self.__ghost = self.__chasing_ghost
        self.__state = state
        self.__ghost.mount()

    def __get_taget_cell(self) -> Cell:
        condidates_cell: list[tuple[Cell, float]] = list()
        possible_cells: list[Cell] = self.__get_possible_target_cells()
        pacman_center_x, pacman_center_y = self.__target_position.x - self._maze.position.x + self._size / 2, self.__target_position.y - self._maze.position.y + self._size / 2
        for target_cell in possible_cells:
            target_cell_center_x, target_cell_center_y = target_cell.x + self.__half_cell_size , target_cell.y + self.__half_cell_size
            distance: float = math.dist([pacman_center_x, pacman_center_y], [target_cell_center_x, target_cell_center_y])
            print("distance", distance)
            condidates_cell.append((target_cell, distance))
        condidates_cell.sort(key=lambda item: item[1])
        match self.__state:
            case GhostState.RUNNING:
                target_cell, _ = condidates_cell[-1]
            case GhostState.CHASING:
                target_cell, _ = condidates_cell[0]
        return target_cell

    def __get_possible_target_cells(self) -> list[Cell]:
        current_cell: Cell = self.__current_cell()
        col, row = current_cell.col, current_cell.row
        possible_target_cells: list[Cell] = list()
        target_cell: Cell
        if col > 0:
            target_cell = self._maze.cells[row][col - 1]
            if not target_cell.west and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)
                self.__previous_cells = [(target_cell.col, target_cell.row)] + self.__previous_cells
        if col < self._maze.total_cols - 1: 
            target_cell = self._maze.cells[row][col + 1]
            if not target_cell.east and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)
                self.__previous_cells = [(target_cell.col, target_cell.row)] + self.__previous_cells
        if row > 0:
            target_cell = self._maze.cells[row - 1][col]
            if not target_cell.north and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)
                self.__previous_cells = [(target_cell.col, target_cell.row)] + self.__previous_cells
        if row < self._maze.total_rows - 1:
            target_cell = self._maze.cells[row + 1][col]
            if not target_cell.south and not target_cell.is_42_cell:
                possible_target_cells.append(target_cell)
                # self.__previous_cells = [(target_cell.col, target_cell.row)] + self.__previous_cells
        # self.__previous_cells = self.__previous_cells[:4]
        return possible_target_cells

    @override
    def position(self) -> Vector2:
        x, y = self._position
        return Vector2(x=x, y=y)

    def __current_cell(self) -> Cell:
        x, y = self.__ghost.position.x - self._maze.position.x, self.__ghost.position.y - self._maze.position.y
        col, row = self._maze.x_y_to_col_row(x=int(x), y=int(y))
        current_cell: Cell = self._maze.cells[row][col]
        return current_cell

    def set_position(self, x: int, y: int) -> None:
        self.__running_ghost.position.x = x + self._maze.position.x
        self.__chasing_ghost.position.y = y + self._maze.position.y
