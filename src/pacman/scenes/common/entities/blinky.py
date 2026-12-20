import math
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost
from src.pacman.scenes.common.maze import Maze, Cell
from typing import override, final
from src.enums import Direction
from .pacman import Pacman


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
        self.__start_cell = self._maze.cells[0][0]

        self.__shortest_path: list[Cell] = []
        self.__is_killed: bool = False

    def __are_on_same_cell(self, ghost_cell: Cell, pacman_cell: Cell) -> bool:
        return ghost_cell == pacman_cell

    def __go_to_start_cell(
        self,
        ghost_x: float,
        ghost_y: float,
        ghost_cell: Cell,
        pacman_cell: Cell,
        pacman_x: float,
        pacman_y: float
    ) -> None:
        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size
        )
        if self.__are_on_same_cell(ghost_cell, pacman_cell) and not self.__shortest_path:
            self.__shortest_path = self.__get_shortest_path(ghost_cell, self.__start_cell)
            if len(self.__shortest_path) > 1:
                self._direction = self.__get_next_direction_by_cell(
                    self.__shortest_path[0], self.__shortest_path[1]
                )
            speed = self._size * 0.02
            self.__advance(speed *5, ghost_x, ghost_y, ghost_cell, pacman_cell, pacman_x, pacman_y)
        if not self.__shortest_path:
            self.__shortest_path = self.__get_shortest_path(ghost_cell, self.__start_cell)
            if not self.__shortest_path:
                return

        if self.__are_on_same_cell(ghost_cell, self.__start_cell):
            if math.dist((ghost_x, ghost_y), cell_center) == 0.:
                self.__is_killed = False

                self._killed_ghost.unmount()
                self._killed_ghost.hide_all()
                self._current_ghost = self._ghost
                self._ghost.mount()
                self._ghost.display_all()
                # self._direction = None
                self.__shortest_path = []
        else:
            distance = math.dist((ghost_x, ghost_y), cell_center)
            if not distance or self._direction is None:
                if len(self.__shortest_path) <= 1:
                    pass
                else:
                    self._direction = self.__get_next_direction_by_cell(
                        self.__shortest_path[0], self.__shortest_path[1]
                    )
                self.__shortest_path.pop(0)
            else:
                self._direction = Direction((self._direction.value + 2) % 4)

        speed = self._size * .02
        self.__advance(speed * 5, ghost_x, ghost_y, ghost_cell, self.__start_cell, self.__start_cell.x, self.__start_cell.y)


    @override
    def update(self) -> None:
        pacman_position = self._pacman.position()
        pacman_x = pacman_position.x - self._maze.position.x
        pacman_y = pacman_position.y - self._maze.position.y
        ghost_x = self._current_ghost.position.x - self._maze.position.x
        ghost_y = self._current_ghost.position.y - self._maze.position.y

        pacman_cell = self.__get_cell_from_position(pacman_x, pacman_y)
        ghost_cell = self.__get_cell_from_position(ghost_x, ghost_y)
        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size
        )
        if self.__is_killed:
            self.__shortest_path = []
            self.__go_to_start_cell(ghost_x, ghost_y, ghost_cell, pacman_cell, pacman_x, pacman_y)
            return

        import time
        # is_at_cell_center = math.dist((ghost_x, ghost_y), cell_center) == 0

        if self.__are_on_same_cell(ghost_cell, pacman_cell):
            if self.is_collide(self._pacman):
                self._ghost.unmount()
                self._ghost.hide_all()
                self._killed_ghost.mount()
                self._killed_ghost.display_all()
                self._current_ghost = self._killed_ghost
                self.__is_killed = True
                return

            if math.dist((ghost_x, ghost_y), cell_center) == 0.:
                self.__shortest_path = [ghost_cell]
                self._direction = None
            elif len(self.__shortest_path) <= 1:
                self._direction = None
            speed = self._size * .02
            self.__advance(speed, ghost_x, ghost_y, ghost_cell, pacman_cell, pacman_x, pacman_y)
            return

        if self.__need_new_path(ghost_x, ghost_y, ghost_cell):
            self.__shortest_path = self.__get_shortest_path(ghost_cell, pacman_cell)

        if len(self.__shortest_path) <= 1:
            self._direction = None
        else:
            distance = math.dist((ghost_x, ghost_y), cell_center)
            if not distance or self._direction is None:
                self._direction = self.__get_next_direction_by_cell(
                    self.__shortest_path[0], self.__shortest_path[1]
                )

        speed = self._size * .02
        self.__advance(speed, ghost_x, ghost_y, ghost_cell, pacman_cell, pacman_x, pacman_y)

    def __need_new_path(self, ghost_x: float, ghost_y: float, ghost_cell: Cell) -> bool:
        cell_center = (
            ghost_cell.x + self._maze.cell_border_size,
            ghost_cell.y + self._maze.cell_border_size
        )

        distance = math.dist((ghost_x, ghost_y), cell_center)
        if not distance or len(self.__shortest_path) <= 1:
            return True
        return False

    def __get_cell_from_position(self, x: float, y: float) -> Cell:
        center_x = x + self._size / 2
        center_y = y + self._size / 2
        col, row = self._maze.x_y_to_col_row(int(center_x), int(center_y))
        return self._maze.cells[row][col]

    def __get_next_direction_by_cell(self, ghost_cell: Cell, next_cell: Cell) -> Direction:
        direction = self._directions.get((
                next_cell.row - ghost_cell.row,
                next_cell.col - ghost_cell.col
        ))
        return direction

    def render(self) -> None:
        self._current_ghost.render()

    def _change_ghost_direction(self, direction: Direction) -> None:
        # target: FrameImage = 
        # match direction:
        #     case Direction.LEFT:
        #         target = self._ghost
        #     case Direction.RIGHT: # continue here 
        #         target = self._ghost
        #     case Direction.UP:
        #         return
        #     case Direction.DOWN:
        #         return
        # if target is self._ghost:
        #     return
        # target.position.x = self._ghost.position.x
        # target.position.y = self._ghost.position.y
        self._current_ghost.unmount()
        # self._ghost = target
        self._current_ghost = self._current_ghost
        self._current_ghost.mount()

    #__advance
    def __advance(
        self,
        step: float,
        x: float,
        y: float,
        current_cell: Cell,
        pacman_cell: Cell,
        pacman_x: float,
        pacman_y: float
    ) -> None:
        are_on_same_cell = self.__are_on_same_cell(current_cell, pacman_cell)
        same_cell_target = are_on_same_cell and len(self.__shortest_path) <= 1

        if same_cell_target or len(self.__shortest_path) <= 1:
            wall_check_cell = current_cell
        else:
            wall_check_cell = self.__shortest_path[0]


        if same_cell_target:
            target_x, target_y = pacman_x, pacman_y
        elif len(self.__shortest_path) > 1:
            target_cell = self.__shortest_path[1]
            target_x = target_cell.x + self._maze.cell_border_size
            target_y = target_cell.y + self._maze.cell_border_size
        else:
            target_cell = self.__shortest_path[0] if self.__shortest_path else None
            if target_cell is None:
                return
            target_x = target_cell.x + self._maze.cell_border_size
            target_y = target_cell.y + self._maze.cell_border_size

        match self._direction:
            case Direction.UP:
                step = min(step, max(0, y - target_y))
                if wall_check_cell.north:
                    north_limit = wall_check_cell.y + self._maze.cell_border_size
                    step = min(step, max(0, y - north_limit))
                self._ghost.position.y -= step
                self._killed_ghost.position.y -= step
            case Direction.DOWN:
                step = min(step, max(0, target_y - y))
                if wall_check_cell.south:
                    south_limit = wall_check_cell.y + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, south_limit - y))
                self._ghost.position.y += step
                self._killed_ghost.position.y += step
            case Direction.LEFT:
                step = min(step, max(0, x - target_x))
                if wall_check_cell.west:
                    west_limit = wall_check_cell.x + self._maze.cell_border_size
                    step = min(step, max(0, x - west_limit))
                self._ghost.position.x -= step
                self._killed_ghost.position.x -= step
            case Direction.RIGHT:
                step = min(step, max(0, target_x - x))
                if wall_check_cell.east:
                    east_limit = wall_check_cell.x + self._maze.cell_border_size + self._maze.cell_content_size - self._size
                    step = min(step, max(0, east_limit - x))
                self._ghost.position.x += step
                self._killed_ghost.position.x += step
            case _:
                ...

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

    def __get_target_cell(self, pacman_row: int, pacman_col: int) -> Cell:
        cell: Cell = self._maze.cells[pacman_row][pacman_col]

        if self._pacman_direction == None:
            return cell

        elif self._pacman_direction == Direction.UP:
            pacman_row -= 4
            max_target_row = max(0, pacman_row)
            return self._maze.cells[max_target_row][pacman_col]
        
        elif self._pacman_direction == Direction.RIGHT:
            pacman_col += 4
            min_target_col = min(self._maze.total_cols - 1, pacman_col)
            return self._maze.cells[pacman_row][min_target_col]
        
        elif self._pacman_direction == Direction.DOWN:
            pacman_row += 4
            min_target_row = min(self._maze.total_rows - 1, pacman_row)
            return self._maze.cells[min_target_row][pacman_col]
        
        elif self._pacman_direction == Direction.LEFT:
            pacman_col -= 4
            max_target_col = max(0, pacman_col)
            return self._maze.cells[pacman_row][max_target_col]

        return cell

    def position_on_maze(self) -> tuple[int, int]:
        return int(self._current_ghost.position.x - self._maze.position.x), int(self._current_ghost.position.y - self._maze.position.y)

    def direction(self) -> Direction | None:
        return self._direction
