"""Maze used by the tutorial scene."""

from src.core import (
    ImageType,
    PixelImage,
    Engine,
    GridImage,
    Container,
    BaseImage,
)
from src.pacman.scenes.common import Maze, Cell
from src.mazegenerator import MazeGenerator

TOTAL_ROWS = 12
TOTAL_COLS = 13


class InstructionsMaze:
    """Wrap the tutorial's maze and add a shaking effect."""

    _SHAKING_TIME: float = 0.5
    _MAZE_WIDTH: float = 0.69
    _MAZE_HEIGHT: float = 0.69


    def __init__(
        self,
        *,
        engine: Engine,
        parent: BaseImage,
        maze_generator: MazeGenerator,
    ) -> None:
        """Create the maze inside a centered container.

        Args:
            engine: Game engine used to create the elements.
            parent: Image that holds the maze.
            maze_generator: Generator providing the maze layout.
        """
        self.__parent: BaseImage = parent
        self.__engine: Engine = engine
        self.__maze_generator: MazeGenerator = maze_generator
        self.__maze_container: Container = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=self._MAZE_WIDTH,
                height=self._MAZE_HEIGHT,
                position=(0.5, 0.54),
            )
            .set_parent(self.__parent)
            .to_center()
            .create()
        )
        self.__maze: Maze = Maze(
            engine=self.__engine,
            maze_generator=self.__maze_generator,
            parent=self.__maze_container,
            total_cols=TOTAL_COLS,
            total_rows=TOTAL_ROWS,
        )
        self.__time_passed: float = self._SHAKING_TIME
        self.__shaking_space: int = 3

    def mount(self) -> None:
        """Display the maze."""
        self.__maze_container.mount()
        self.__maze.mount()

    def unmount(self) -> None:
        """Hide the maze."""
        self.__maze_container.unmount()
        self.__maze.unmount()

    @property
    def maze(self) -> Maze:
        """The underlying maze."""
        return self.__maze

    def draw(self) -> None:
        """Draw the maze layout."""
        self.__maze.draw()

    @property
    def total_rows(self) -> int:
        """Number of maze rows."""
        return TOTAL_ROWS

    @property
    def total_cols(self) -> int:
        """Number of maze columns."""
        return TOTAL_COLS

    def __getitem__(self, index: int) -> list[Cell]:
        """Return one row of cells.

        Args:
            index: Row index.

        Returns:
            The cells of the row.
        """
        return self.__maze.cells[index]

    @property
    def maze_img(self) -> PixelImage:
        """Image on which the maze is drawn."""
        return self.__maze.maze

    @property
    def cell_content_size(self) -> int:
        """Size of the area inside a cell's borders."""
        return self.__maze.cell_content_size

    @property
    def cell_size(self) -> int:
        """Size of a cell."""
        return self.__maze.cell_size

    @property
    def cell_border_size(self) -> int:
        """Thickness of a cell's border."""
        return self.__maze.cell_border_size

    @property
    def cells_42(self) -> list[tuple[int, int]]:
        """Cells forming the "42" pattern, as ``(col, row)``."""
        return self.__maze.cells_42

    @property
    def maze_background(self) -> Container:
        """Background of the maze."""
        return self.__maze.maze_background

    @property
    def maze_wrapper(self) -> GridImage:
        """Image framing the maze."""
        return self.__maze.maze_wrapper

    def shake(self) -> None:
        """Start the shaking effect."""
        self.__time_passed = 0.0

    def update(self) -> None:
        """Advance the shaking effect, if it is running.

        The maze returns to its original position when the effect ends.
        """
        if self.__time_passed < self._SHAKING_TIME:
            self.__shaking_space *= -1
            self.__maze.move(x=self.__shaking_space, y=self.__shaking_space)
            self.__time_passed += self.__engine.delta_time
            if self.__time_passed >= self._SHAKING_TIME:
                self.__maze.reset_position()

    def is_shaking(self) -> bool:
        """Check whether the shaking effect is running.

        Returns:
            True while the maze is shaking.
        """
        return self.__time_passed < self._SHAKING_TIME

    def render(self) -> None:
        """Render the maze."""
        self.__maze.render()
