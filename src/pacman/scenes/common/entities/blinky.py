import math
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost
from src.pacman.scenes.common.maze import Maze, Cell
from typing import override, final
from src.enums import Direction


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
        pacman_position: Vector2,
        pacman_direction: Direction | None = None
    ) -> None:
        self._path: str = "src/assests/frames/blinky.png"
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
            maze=maze,
            speed=speed,
            pacman_position=pacman_position,
            pacman_direction=pacman_direction
        )
        self._ghost: FrameImage = self._new_ghost()

        self.__shortest_path: list[Cell] = []
        self.__shortest_path_index = 0
        self._next_direction: Direction | None = None
        self.__current_cell: Cell = self.__init_ghost_cell()
        self.__next_cell: Cell = self.__current_cell

    def __init_ghost_cell(self) -> Cell:
        ghost_x, ghost_y = self.position_on_maze()
        ghost_col, ghost_row = self._maze.x_y_to_col_row(ghost_x, ghost_y)
        return self._maze.cells[ghost_row][ghost_col]

    @override
    def update(self) -> None:

        # TODO: make the step dynamic
        # velocity: int = int(self._maze.cell_size * 1.5)
        # step: int = int(max(1, int(velocity * elapsed_time)))
        # ghost_x, ghost_y = self.position_on_maze()
        # ghost_col, ghost_row = self._maze.x_y_to_col_row(ghost_x, ghost_y)
        # cell: Cell = self._maze.cells[ghost_row][ghost_col]
        pacman_x, pacman_y = (int(self._pacman_position.x - self._maze.position.x), int(self._pacman_position.y - self._maze.position.y))
        pacman_col, pacman_row = self._maze.x_y_to_col_row(pacman_x, pacman_y)
        print(pacman_col, pacman_row)

        half_cell_content = self._maze.cell_content_size / 2
        cell_border = self._maze.cell_border_size

        ghost_x, ghost_y = self.position_on_maze()
        col, row = self._maze.x_y_to_col_row(ghost_x, ghost_y)
        if math.dist((pacman_x, pacman_y), (ghost_x, ghost_y)) == .0:
            return 
        elif ((math.dist((ghost_x + half_cell_content, ghost_y + half_cell_content), (self.__next_cell.x + cell_border + half_cell_content, self.__next_cell.y + half_cell_content + cell_border)) == 0.)
        ):
            self.__shortest_path_index += 1
            if  self.__shortest_path_index < len(self.__shortest_path):
                self.__current_cell = self.__next_cell
                self.__next_cell = self.__shortest_path[self.__shortest_path_index]
                self._direction = self.__get_next_direction_by_cell(self.__current_cell, self.__next_cell)
            else:
                self.__shortest_path = self.__get_shortest_path(self.__current_cell, self._maze.cells[pacman_row][pacman_col])
                self.__shortest_path_index = 0
                self.__next_cell = self.__shortest_path[self.__shortest_path_index]
                self._direction = self.__get_next_direction_by_cell(self.__current_cell, self.__next_cell)
        speed: float = self._maze.cell_size * .02
        current_cell = self._maze.cells[row][col]
        print(self._direction)
        print(self.__current_cell.col, self.__current_cell.row)
        print(self.__next_cell.col, self.__current_cell.row)
        self.__advance(1, ghost_x, ghost_y, current_cell)
        
    def render(self) -> None:
        self._ghost.render()


    def __get_next_direction_by_cell(self, ghost_cell: Cell, next_cell: Cell) -> Direction:
        direction = self._directions.get((
                next_cell.row - ghost_cell.row,
                next_cell.col - ghost_cell.col
        ))
        return direction

    def __get_current_cell(self, ghost_x: int, ghost_y: int) -> Cell:
        center_x: float = ghost_x + self._size / 2
        center_y: float = ghost_y + self._size / 2
        col, row = self._maze.x_y_to_col_row(int(center_x), int(center_y))
        return self._maze.cells[row][col]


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
        self._ghost.unmount()
        # self._ghost = target
        self._ghost = self._ghost
        self._ghost.mount()

    #__advance
    def __advance( self, step: float, x: int, y: int, cell: Cell) -> None:
        match self._direction:
            case Direction.UP:
                if cell.north:
                    north_wall_y = cell.y + self._maze.cell_border_size
                    distance_to_wall = y - north_wall_y
                    step = min(step, abs(distance_to_wall))
                self._ghost.position.y -= step
            case Direction.DOWN:
                if cell.south:
                    south_border_y = cell.y + self._maze.cell_border_size + self._maze.cell_content_size
                    distance_to_wall = south_border_y - (y + self._size)
                    step = min(step, abs(distance_to_wall))
                self._ghost.position.y += step
            case Direction.LEFT:
                if cell.west:
                    west_wall_x: int = cell.x + self._maze.cell_border_size
                    distance_to_wall = x - west_wall_x
                    step = min(step, abs(distance_to_wall))
                self._ghost.position.x -= step
            case Direction.RIGHT:
                if cell.east:
                    right_border_x = cell.x + self._maze.cell_border_size + self._size
                    distance_to_wall = right_border_x - (x + self._size)
                    step = min(step, abs(distance_to_wall))
                self._ghost.position.x += step

    def __get_shortest_path(
        self,
        ghost_cell: Cell,
        pacman_cell: Cell
    ) -> list[Cell]:
        # print("is_running....")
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
        return int(self._ghost.position.x - self._maze.position.x), int(self._ghost.position.y - self._maze.position.y)

    def direction(self) -> Direction | None:
        return self._direction
