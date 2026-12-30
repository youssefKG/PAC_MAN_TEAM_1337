import random
import math
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost, GhostState
from src.pacman.scenes.common.maze import Maze, Cell
from typing import final, override
from src.enums import Direction
from .pacman import Pacman


@final
class Blinky(Ghost):
    _path = "src/assests/frames/blinky.png"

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
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed,
            pacman=pacman
        )
        self.__start_cell: Cell = self.__get_cell_from_position(*position)
        self.__current_cell: Cell = self.__start_cell
        self.last_direction: Direction | None = None

    def __move_to_start_cell(self) -> None:
        target_position = Vector2(
            x=self._maze.position.x + self.__start_cell.x + self._maze.cell_border_size,
            y=self._maze.position.y + self.__start_cell.y + self._maze.cell_border_size,
        )
        for ghost_image in (self._ghost, self._killed_ghost):
            ghost_image.position.move_to(target_position)

    def __respawn(self) -> None:
        self.__move_to_start_cell()
        self.__current_cell = self.__start_cell
        self._switch_ghost_image(self._ghost)
        self._direction = None
        self.last_direction = None

    @override
    def update(self) -> None:
        if self._ghost_state == GhostState.RESPAWN:
            self.__respawn()
            return
        if self._pacman is None:
            return

        ghost_x, ghost_y, ghost_cell, at_cell_center = self.__get_movement_position()
        match self._ghost_state:
            case GhostState.PACMAN_RESPAWN:
                self._ghost_state = GhostState.RANDOM
                return
            case GhostState.NORMAL:
                self._switch_ghost_image(self._ghost)
                if at_cell_center:
                    self.__choose_normal_direction(ghost_cell, self.__get_pacman_cell(self._pacman))
            case GhostState.FRIGHTENED:
                self._switch_ghost_image(self._killed_ghost)
                if at_cell_center:
                    self.__choose_frightened_direction(ghost_cell, self.__get_pacman_cell(self._pacman))
            case GhostState.RANDOM:
                self._switch_ghost_image(self._ghost)
                if at_cell_center:
                    self.__choose_random_direction(ghost_cell)

        if self._direction is not None:
            self._advance(self._size * .01, ghost_x, ghost_y, ghost_cell, self.__current_cell)

    def __get_pacman_cell(self, pacman: Pacman) -> Cell:
        position = pacman.position()
        return self.__get_cell_from_position(
            position.x - self._maze.position.x,
            position.y - self._maze.position.y,
        )

    def __get_movement_position(self) -> tuple[float, float, Cell, bool]:
        ghost_x = self._current_ghost.position.x - self._maze.position.x
        ghost_y = self._current_ghost.position.y - self._maze.position.y
        ghost_cell = self.__get_cell_from_position(ghost_x, ghost_y)

        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size,
        )
        # Allow for fractional coordinates in the instructions scene.
        at_cell_center = math.dist((ghost_x, ghost_y), cell_center) <= 0.000001
        if at_cell_center:
            ghost_x, ghost_y = cell_center
            for sprite in (self._ghost, self._killed_ghost):
                sprite.position.x = self._maze.position.x + ghost_x
                sprite.position.y = self._maze.position.y + ghost_y

        return ghost_x, ghost_y, ghost_cell, at_cell_center

    def __get_forward_neighbors(self, ghost_cell: Cell) -> list[Cell]:
        neighboring_cells = self._get_available_cells(ghost_cell)
        if len(neighboring_cells) <= 1 or self._direction is None:
            return neighboring_cells

        return [
            cell for cell in neighboring_cells
            if self.__direction_to_cell(cell, ghost_cell) != self._direction
        ]

    def __choose_normal_direction(self, ghost_cell: Cell, pacman_cell: Cell) -> None:
        neighboring_cells = self.__get_forward_neighbors(ghost_cell)
        target = min(neighboring_cells, key=lambda cell: self.__distance_between_cells(cell, pacman_cell), default=None)
        self.__set_target_cell(ghost_cell, target)

    def __choose_frightened_direction(self, ghost_cell: Cell, pacman_cell: Cell) -> None:
        # Frightened Blinky can reverse immediately.
        neighboring_cells = self._get_available_cells(ghost_cell)
        target = max(neighboring_cells, key=lambda cell: self.__distance_between_cells(cell, pacman_cell),
                     default=self.__current_cell)
        self.__set_target_cell(ghost_cell, target)

    def __choose_random_direction(self, ghost_cell: Cell) -> None:
        neighboring_cells = self.__get_forward_neighbors(ghost_cell)
        target = random.choice(neighboring_cells) if neighboring_cells else None
        self.__set_target_cell(ghost_cell, target)

    def __set_target_cell(self, ghost_cell: Cell, target: Cell | None) -> None:
        if target is None:
            self._direction = None
            return
        if self._ghost_state != GhostState.FRIGHTENED:
            self.last_direction = self._direction
        self.__current_cell = target
        self._direction = self.__direction_to_cell(ghost_cell, target)

    @staticmethod
    def __distance_between_cells(cell: Cell, pacman_cell: Cell) -> float:
        return math.dist((cell.x, cell.y), (pacman_cell.x, pacman_cell.y))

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

    def _switch_ghost_image(self, image: FrameImage) -> None:
        if image is self._current_ghost:
            return
        position = self._current_ghost.position
        image.position.x = position.x
        image.position.y = position.y
        self._current_ghost.unmount()
        self._current_ghost = image
        self._current_ghost.mount()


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


    def __get_cell_from_position(self, x: float, y: float) -> Cell:
        center_x = x + self._size / 2
        center_y = y + self._size / 2
        cell_size = self._maze.cell_size
        row = math.floor(center_y / cell_size)
        col = math.floor(center_x / cell_size)
        row = max(0, min(row, len(self._maze.cells) - 1))
        col = max(0, min(col, len(self._maze.cells[row]) - 1))
        return self._maze.cells[row][col]

    def __direction_to_cell(self, ghost_cell: Cell, next_cell: Cell) -> Direction | None:
        direction = self._directions.get((
                next_cell.row - ghost_cell.row,
                next_cell.col - ghost_cell.col
        ))
        return direction

    def render(self) -> None:
        self._current_ghost.render()

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return int(self._current_ghost.position.x - self._maze.position.x), int(self._current_ghost.position.y - self._maze.position.y)

    def direction(self) -> Direction | None:
        return self._direction

    def delete(self) -> None:
        self._ghost.delete()
