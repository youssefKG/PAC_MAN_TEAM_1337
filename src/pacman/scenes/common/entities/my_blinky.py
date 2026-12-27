from enum import Enum, auto
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2, ImageType
from .ghost import Ghost, GhostState
from src.pacman.scenes.common.maze import Maze, Cell
from typing import override, final
from src.enums import Direction
from .pacman import Pacman
import math



class MyGhostState(Enum):
    RUNNING = auto()
    CHASING = auto()


@final
class Blinky(Ghost):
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
        pacman: Pacman | None = None
    ) -> None:
        self._path: str = "src/assests/frames/blinky.png"
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed,
            pacman=pacman
        )
        self.__start_cell: Cell = self._maze.cells[0][0]
        self.__current_cell: Cell = self.__start_cell
        self.last_direction: Direction | None = None
        self.__is_eaten: bool = False
        self.__return_to_cell_center: bool = False
        self.__revive_time: float | None = None
        self.__start_respawn_time: float | None = None
        self.__frightened_start_time: float | None = None
        self.__start_pacman_respawn: float | None = None
        self.__time_passed_from_last_shortest_path: float = 0.
        self.__my_ghost_state: MyGhostState = MyGhostState.RUNNING
        self.__running_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/GreenGhost.png")
        self.__chasing_ghost: FrameImage = self.__new_ghost(path="src/assests/frames/blinky.png")
        self.__ghost: FrameImage = self.__chasing_ghost
        self.__current_direction: Direction = Direction.DOWN
        self.__shortest_path: list[Cell] = self.__run_shortest_path()
        self.__current_idx: int = 0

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
        cell_col, cell_row = self._maze.x_y_to_col_row(x=int(self.__ghost.position.x), y=int(self.__ghost.position.y))
        match self.__my_ghost_state:
            case MyGhostState.RUNNING:
                pass
            case MyGhostState.CHASING:
                pass
        # self._advance(self._size * .02, ghost_x, ghost_y, ghost_cell, self.__current_cell)

    def __try_change_direction(self) -> None:
        if self.__current_idx == len(self.__shortest_path) or self._pacman is None:
            return
        target_cell: Cell = self.__shortest_path[self.__current_idx + 1]
        pacman_x, pacman_y = self._pacman.position().x, self._pacman.position().y
        target_cell_center_x, target_cell_center_y = target_cell.x + self._maze.cell_border_size + self._maze.cell_content_size / 2, target_cell.y + self._maze.cell_border_size + self._maze.cell_content_size / 2
        center_pacman_x, center_pacman_y = pacman_x + self._maze.cell_content_size / 2,  pacman_y + self._maze.cell_content_size / 2
        if math.dist((target_cell_center_x, target_cell_center_y), (center_pacman_x, center_pacman_y)) == .0:
            self.__current_idx += 1
            target_cell = self.__shortest_path[self.__current_idx]
            pacman_col, pacman_row = self._maze.x_y_to_col_row(int(pacman_x), int(pacman_y))
            target_col, target_row = target_cell.col, target_cell.row
            new_direction: Direction | None = self.__get_direction_between_two_cell(pacman_row, pacman_col, target_col, target_row)
            if new_direction is not None and self._direction != new_direction:
                self._direction = new_direction

    def change_ghost_state(self, ghost_state: MyGhostState) -> None:
        pass

    def __get_direction_between_two_cell(self, source_row: int, source_col: int, target_row: int, target_col: int) -> Direction | None:
        if source_row - target_row < 0:
            return Direction.UP
        elif source_row - target_row > 0:
            return Direction.DOWN
        elif source_col - target_row < 0:
            return Direction.RIGHT
        elif source_col - source_row > 0:
            return Direction.LEFT
        return None

    def get_direction(self, x: float, y: float, cell: Cell) -> Direction | None:
        left = cell.x + self._maze.cell_border_size
        right = left + self._maze.cell_content_size
        top = cell.y + self._maze.cell_border_size
        bottom = top + self._maze.cell_content_size

        if x <= left:
            return Direction.LEFT
        if x + self._size >= right:
            return Direction.RIGHT
        if y <= top:
            return Direction.UP
        if y + self._size >= bottom:
            return Direction.DOWN
        return None

    def _advance(self, step: float, x: float, y: float, cell: Cell, target_cell: Cell) -> None:
        target_x = target_cell.x + self._maze.cell_border_size
        target_y = target_cell.y + self._maze.cell_border_size

        match self._direction:
            case Direction.UP:
                step = min(step, max(0, y - target_y))
                if cell.north:
                    north_wall_y = cell.y + self._maze.cell_border_size
                    step = min(step, max(0, y - north_wall_y))
                self._ghost.position.y -= step
                self._killed_ghost.position.y -= step
            case Direction.DOWN :
                if cell.south:
                    south_limit = cell.y + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, south_limit - y))
                step = min(step, max(0, target_y - y))
                self._ghost.position.y += step
                self._killed_ghost.position.y += step
            case Direction.LEFT:
                step = min(step, max(0, x - target_x))
                if cell.west:
                    west_wall_x: int = cell.x + self._maze.cell_border_size
                    step = min(step, max(0, x - west_wall_x))
                self._ghost.position.x -= step
                self._killed_ghost.position.x -= step
            case Direction.RIGHT:
                step = min(step, max(0, target_x - x))
                if cell.east:
                    east_limit = cell.x + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, east_limit - x))
                self._ghost.position.x += step
                self._killed_ghost.position.x += step
            case None:
                ...

   
    def __run_shortest_path(self) -> list[Cell]:
        if self._pacman is None:
            return list()
        pacman_row, pacman_col = self._maze.x_y_to_col_row(int(self._pacman.position().x), int(self._pacman.position().y))
        ghost_col, ghost_row = self._maze.x_y_to_col_row(x=int(self.__ghost.position.x), y=int(self.__ghost.position.y))
        shortest_path: list[Cell] = self.__get_shortest_path(self._maze.cells[ghost_row][ghost_col], self._maze.cells[pacman_row][pacman_col])
        return shortest_path

    def _get_available_cells(self, cell: Cell) -> list[Cell]:
        available_cells: list[Cell] = []

        #NORTH
        if not cell.north and cell.row > 0:
            north_cell: Cell = self._maze.cells[cell.row - 1][cell.col]
            available_cells.append(north_cell)
        
        #EAST
        if not cell.east and cell.col < self._maze.total_cols - 1:
            east_cell: Cell = self._maze.cells[cell.row][cell.col + 1]
            available_cells.append(east_cell)

        #SOUTH
        if not cell.south and cell.row < self._maze.total_rows - 1:
            south_cell: Cell = self._maze.cells[cell.row + 1][cell.col]
            available_cells.append(south_cell)

        #WEST
        if not cell.west and cell.col > 0:
            west_cell: Cell = self._maze.cells[cell.row][cell.col - 1]
            available_cells.append(west_cell)

        return available_cells

    def render(self) -> None:
        self._current_ghost.render()

    def __get_shortest_path(
        self,
        ghost_cell: Cell,
        pacman_cell: Cell
    ) -> list[Cell]:
        visited_cells: set[Cell] = set()
        my_queue: list[list[Cell]] = list()

        my_queue.append([ghost_cell])
        visited_cells.add(ghost_cell)

        while my_queue:
            current_path: list[Cell] = my_queue.pop(0)            
            current_cell = current_path[-1]
             
            if current_cell == pacman_cell:
                return current_path

            open_cells = self._get_available_cells(current_cell)
            for cell in open_cells:
                if cell not in visited_cells:
                    visited_cells.add(cell)
                    new_path: list[Cell] = current_path + [cell]
                    my_queue.append(new_path)
        return []

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return int(self._current_ghost.position.x - self._maze.position.x), int(self._current_ghost.position.y - self._maze.position.y)

    def direction(self) -> Direction | None:
        return self._direction

    def delete(self) -> None:
        self._ghost.delete()
