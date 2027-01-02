"""Implement Blinky, a ghost entity with chasing and running behaviors.

Manage ghost animations, movement, maze navigation, target cell selection,
and transitions between behavioral states.
"""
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
        """Initialize Blinky with its animations and navigation state.

        Args:
            engine: Engine responsible for managing ghost images.
            parent: Parent image containing the ghost.
            size: Dimensions of the ghost.
            position: Initial position in the maze.
            maze: Maze used for navigation.
            speed: Base movement speed.
            target_position: Position used as the ghost's navigation target.
        """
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
        """Create a ghost animation from the specified sprite sheet.

        Args:
            path: Path to the ghost sprite sheet.

        Returns:
            The initialized ghost animation.
        """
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
        """Check whether the ghost has reached its current target cell.

        Returns:
            True if the distance to the target is within one movement step.
        """
        ghost_center_x, ghost_center_y = self.__ghost_center()
        target_x, target_y = self.__center_cell_coordinates(self.__target_cell)
        distance = math.dist(
            (ghost_center_x, ghost_center_y), (target_x, target_y)
        )
        return distance <= self.__speed

    @override
    def update(self) -> None:
        """Update the ghost position and advance its movement."""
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
        """Render the currently active ghost animation."""
        self.__ghost.render()

    def __get_direction_between_two_cell(self) -> Direction | None:
        """Determine the movement direction toward the target cell.

        Returns:
            The direction toward the target cell, or None if no valid
            direction is available.
        """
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
        """Get the ghost position relative to the maze origin.

        Returns:
            The ghost's horizontal and vertical coordinates relative to
            the maze.
        """
        return (
            int(self.__ghost.position.x - self._maze.position.x),
            int(self.__ghost.position.y - self._maze.position.y),
        )

    def direction(self) -> Direction | None:
        """Get the ghost's current movement direction.

        Returns:
            The current direction, or None if no direction is assigned.
        """
        return self._direction

    def delete(self) -> None:
        """Delete both ghost animations and release their resources."""
        self.__running_ghost.delete()
        self.__chasing_ghost.delete()

    def mount(self) -> None:
        """Mount the currently active ghost animation."""
        self.__ghost.mount()

    def unmount(self) -> None:
        """Unmount the currently active ghost animation."""
        self.__ghost.unmount()

    def __ghost_center(self) -> tuple[float, float]:
        """Calculate the ghost center relative to the maze origin.

        Returns:
            The horizontal and vertical coordinates of the ghost center.
        """
        return (
            self.__ghost.position.x - self._maze.position.x + self._size / 2,
            self.__ghost.position.y - self._maze.position.y + self._size / 2,
        )

    def _advance(self) -> None:
        """Advance both ghost animations along the current movement direction."""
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
        """Change the ghost behavior and activate its corresponding animation.

        Args:
            state: The behavioral state to activate.
        """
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
        """Select the next cell according to the current ghost state.

        Chasing ghosts prioritize cells closer to the target position,
        while running ghosts prioritize cells farther from it.

        Returns:
            The selected target cell.
        """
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
        """Calculate the center coordinates of a maze cell.

        Args:
            cell: The maze cell to evaluate.

        Returns:
            The horizontal and vertical coordinates of the cell center.
        """
        center_x, center_y = (
            cell.x + self.__half_cell_size,
            cell.y + self.__half_cell_size,
        )
        return center_x, center_y

    def __get_possible_target_cells(self) -> list[Cell]:
        """Retrieve accessible neighboring cells from the current cell.

        Exclude cells separated by walls or marked as 42 cells.

        Returns:
            A list of accessible neighboring cells.
        """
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
        """Get the current position of the active ghost animation.

        Returns:
            The position vector of the ghost.
        """
        return self.__ghost.position

    def __current_cell(self) -> Cell:
        """Identify the maze cell currently occupied by the ghost.

        Returns:
            The cell containing the ghost center.
        """
        x, y = self.__ghost_center()
        col, row = self._maze.x_y_to_col_row(x=int(x), y=int(y))
        current_cell: Cell = self._maze.cells[row][col]
        return current_cell

    def set_position(self, x: float, y: float) -> None:
        """Set the ghost position and recalculate its navigation direction.

        Args:
            x: Horizontal position relative to the maze.
            y: Vertical position relative to the maze.
        """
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
