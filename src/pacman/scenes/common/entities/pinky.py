import random
from src.core import Engine, PixelImage, PngImage, FrameImage, Vector2
from .ghost import Ghost
from src.pacman.scenes.common.maze import Maze, Cell
from src.enums import Direction
from typing import override, final


@final
class Pinky(Ghost):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        size: int,
        position: tuple[int, int],
        maze: Maze,
        speed: int = 90,
        pacman_position: Vector2,
        pacman_direction: Direction | None = None
    ) -> None:
        self._path: str = "src/assests/frames/pinky.png"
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
        self.__direction: Direction | None = None
 
    @override
    def update(self, elapsed_time: float) -> None:
 
        # TODO: make the step dynamic
        velocity: int = int(self._maze.cell_size * 1.5)
        step: int = int(max(1, int(velocity * elapsed_time)))
        ghost_x, ghost_y = self.position_on_maze()
        ghost_col, ghost_row = self._maze.x_y_to_col_row(ghost_x, ghost_y)
        cell: Cell = self._maze.cells[ghost_row][ghost_col]
        
        match self._direction:
            case Direction.UP:
                self._move_up(step, (ghost_x, ghost_y), cell)
            case Direction.DOWN:
                self._move_down(step, (ghost_x, ghost_y), cell)
            case Direction.LEFT:
                self._move_left(step, (ghost_x, ghost_y), cell) 
            case Direction.RIGHT:
                self._move_right(step, (ghost_x, ghost_y), cell)
            case None:
                ...
        self._can_switch_direction((ghost_x, ghost_y), cell)
        self._ghost.update(elapsed_time)

    def _get_available_cells(self, cell: Cell) -> list[Cell]:
        available_cells: list[Cell] = []

        #NORTH
        if not cell.north and cell.row > 0:
            north_cell: Cell = self._maze.cells[cell.row - 1][cell.col]
            available_cells.append(north_cell)
        
        #east
        if not cell.east and cell.col < self._maze.total_cols - 1:
            east_cell: Cell = self._maze.cells[cell.row][cell.col + 1]
            available_cells.append(east_cell)

        #south
        if not cell.south and cell.row < self._maze.total_rows - 1:
            south_cell: Cell = self._maze.cells[cell.row + 1][cell.col]
            available_cells.append(south_cell)
        #west
        if not cell.west and cell.col > 0:
            west_cell: Cell = self._maze.cells[cell.row][cell.col - 1]
            available_cells.append(west_cell)

        return available_cells

    def start(self, direction: Direction) -> None:
        self._direction = direction

    def stop(self) -> None:
        self._direction = None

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
    def _can_switch_direction(
        self,
        ghost_position: tuple[int, int],
        ghost_cell: Cell
    ) -> None:
        x, y = ghost_position 
        pacman_x, pacman_y = (int(self._pacman_position.x - self._maze.position.x), int(self._pacman_position.y - self._maze.position.y))
        pacman_col, pacman_row = self._maze.x_y_to_col_row(pacman_x, pacman_y)
        pacman_cell: Cell = self._maze.cells[pacman_row][pacman_col]
        ghost_cell = self._get_ghost_cell_boundary(x, y)
        
        if self._next_cell != ghost_cell and self._next_cell is not None:
            return

        if len(self.__shortest_path) >= 8:
            self.__shortest_path = self.__shortest_path[1:] 
        else:
            self.__shortest_path = self.__get_shortest_path(ghost_cell, pacman_cell)
        if len(self.__shortest_path) < 2:
            available_cells: list[Cell] = self._get_available_cells(ghost_cell)
            self._next_cell = random.choice(available_cells)
        else:
            self._next_cell = self.__shortest_path[1]
            ghost_cell = self.__shortest_path[0]

        self._direction = self._directions.get((
            self._next_cell.row - ghost_cell.row,
            self._next_cell.col - ghost_cell.col
        ))

        return

    def __get_target_cell(self, pacman_cell: Cell) -> Cell:
        pacman_row, pacman_col = pacman_cell.row, pacman_cell.col
        print(self._pacman_direction)
        if self._pacman_direction == Direction.UP:
            pacman_row -= 4
            return self._maze.cells[max(pacman_row, 0)][pacman_col]
        elif self._pacman_direction == Direction.RIGHT:
            pacman_col += 4
            return self._maze.cells[pacman_row][min(pacman_col, self._maze.total_cols - 1)]
        elif self._pacman_direction == Direction.DOWN:
            pacman_row += 4
            return self._maze.cells[min(pacman_row, self._maze.total_rows - 1)][pacman_col]
        elif self._pacman_direction == Direction.LEFT:
            pacman_col -= 4
            return self._maze.cells[pacman_row][max(0, pacman_col)]
        else:
            return pacman_cell

    @override
    def position_on_maze(self) -> tuple[int, int]:
        return int(self._ghost.position.x - self._maze.position.x), int(self._ghost.position.y - self._maze.position.y)

    @override
    def position(self) -> Vector2:
        return self._ghost.position
