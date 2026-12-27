import random
import math
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost, GhostState
from src.pacman.scenes.common.maze import Maze, Cell
from typing import final, override
from src.enums import Direction
from .direction import Direction as PacmanDirection
from .pacman import Pacman


@final
class Pinky(Ghost):
    _path = "src/assests/frames/pinky.png"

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
        self.__shortest_path: list[Cell] = []

    def _target_cell(self, pacman_cell: Cell) -> Cell:
        direction = self._pacman.direction if self._pacman is not None else None
        return self.__get_target_cell(pacman_cell.row, pacman_cell.col, direction)

    def __get_target_cell(
        self,
        pacman_row: int,
        pacman_col: int,
        pacman_direction: PacmanDirection | None,
    ) -> Cell:
        if pacman_direction == PacmanDirection.UP:
            pacman_row = max(0, pacman_row - 4)
        elif pacman_direction == PacmanDirection.RIGHT:
            pacman_col = min(self._maze.total_cols - 1, pacman_col + 4)
        elif pacman_direction == PacmanDirection.DOWN:
            pacman_row = min(self._maze.total_rows - 1, pacman_row + 4)
        elif pacman_direction == PacmanDirection.LEFT:
            pacman_col = max(0, pacman_col - 4)

        return self._maze.cells[pacman_row][pacman_col]

    def __move_to_start_cell(self) -> None:
        target_position = Vector2(
            x=self._maze.position.x + self.__start_cell.x + self._maze.cell_border_size,
            y=self._maze.position.y + self.__start_cell.y + self._maze.cell_border_size,
        )
        for ghost_image in (self._ghost, self._killed_ghost):
            ghost_image.position.move_to(target_position)

    @override
    def update(self) -> None:
        if self._ghost_state == GhostState.RESPAWN:
            self.__move_to_start_cell()
            self.__current_cell = self.__start_cell
            self._switch_ghost_image(self._ghost)
            self.__shortest_path.clear()
            self._direction = None
            self.last_direction = None
            return

        if self._pacman is None:
            return

        pacman_position = self._pacman.position()
        pacman_x = pacman_position.x - self._maze.position.x
        pacman_y = pacman_position.y - self._maze.position.y
        ghost_x = self._current_ghost.position.x - self._maze.position.x
        ghost_y = self._current_ghost.position.y - self._maze.position.y
        pacman_cell = self.__get_cell_from_position(pacman_x, pacman_y)
        ghost_cell = self.__get_cell_from_position(ghost_x, ghost_y)

        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size,
        )
        at_cell_center = math.dist((ghost_x, ghost_y), cell_center) < 1e-6
        if at_cell_center:
            ghost_x, ghost_y = cell_center
            for sprite in (self._ghost, self._killed_ghost):
                sprite.position.x = self._maze.position.x + ghost_x
                sprite.position.y = self._maze.position.y + ghost_y

        match self._ghost_state:
            case GhostState.NORMAL:
                self._switch_ghost_image(self._ghost)

                # Finish the current passage before turning when frightened mode ends.
                if at_cell_center:
                    target_cell = self._target_cell(pacman_cell)
                    self.__shortest_path = self.__get_shortest_path(ghost_cell, target_cell)
                    if len(self.__shortest_path) <= 1:
                        self._direction = None
                        return
                    self.__current_cell = self.__shortest_path[1]
                    self.last_direction = self._direction
                    self._direction = self.__get_next_direction_by_cell(ghost_cell, self.__current_cell)

                self._advance(self._size * .02, ghost_x, ghost_y, ghost_cell, self.__current_cell)
            case GhostState.FRIGHTENED:
                self._switch_ghost_image(self._killed_ghost)

                max_distance_cell = self.__current_cell
                if at_cell_center:
                    available_cells = self._get_available_cells(ghost_cell)
                    max_distance = -1.0
                    for cell in available_cells:
                        distance_between_pacman_and_cell = math.dist((cell.x, cell.y), (pacman_cell.x, pacman_cell.y))
                        if distance_between_pacman_and_cell > max_distance:
                            max_distance_cell = cell
                            max_distance = distance_between_pacman_and_cell

                    next_direction = self.__get_next_direction_by_cell(ghost_cell, max_distance_cell)
                    self._direction = next_direction 
                    self.__current_cell = max_distance_cell
                self._advance(self._size * .02, ghost_x, ghost_y, ghost_cell, self.__current_cell)
            case GhostState.PACMAN_RESPAWN:
                self._ghost_state = GhostState.RANDOM
            case GhostState.RANDOM:
                self._switch_ghost_image(self._ghost)

                if at_cell_center:
                    available_cells = self._get_available_cells(ghost_cell)
                    if not available_cells:
                        self._direction = None
                        return
                    forward = [
                        cell for cell in available_cells
                        if self.__get_next_direction_by_cell(cell, ghost_cell) != self._direction
                    ]
                    self.__current_cell = random.choice(forward or available_cells)
                    self.last_direction = self._direction
                    self._direction = self.__get_next_direction_by_cell(ghost_cell, self.__current_cell)
                
                self._advance(self._size * .02, ghost_x, ghost_y, ghost_cell, self.__current_cell)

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
        self._current_ghost.hide()
        self._current_ghost = image
        # Reset the frame index before display() enables the selected frame.
        self._current_ghost.mount()
        self._current_ghost.display()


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

    def __get_next_direction_by_cell(self, ghost_cell: Cell, next_cell: Cell) -> Direction | None:
        direction = self._directions.get((
                next_cell.row - ghost_cell.row,
                next_cell.col - ghost_cell.col
        ))
        return direction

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

    def position_on_maze(self) -> tuple[int, int]:
        return int(self._current_ghost.position.x - self._maze.position.x), int(self._current_ghost.position.y - self._maze.position.y)

    def direction(self) -> Direction | None:
        return self._direction
