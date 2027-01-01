from src.mazegenerator import MazeGenerator
from src.core import PixelImage, Engine, ImageType, GridImage
from src.pacman.config_parser.models.level_model import LevelConfig
from src.pacman.scenes.common import Maze, Cell


class MazeLoadError(Exception):
    """The assigned maze package could not build a level."""


class MazeGame:
    """Adapt the assigned generator to the gameplay scene."""

    def __init__(
        self, engine: Engine, parent: PixelImage, level: LevelConfig, seed: int
    ) -> None:
        try:
            # The assigned package requests fresh randomness for seed zero.
            generator = MazeGenerator(
                size=(level.total_cols, level.total_rows),
                seed=seed,
                perfect=False,
            )
        except Exception as error:
            raise MazeLoadError(str(error)) from error
        self.__maze_container: PixelImage = (
            engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.75,
                height=0.75,
                position=(0.5, 0.5),
            )
            .set_parent(parent)
            .to_center()
            .create()
        )

        self.__maze: Maze = Maze(
            engine=engine,
            maze_generator=generator,
            parent=self.__maze_container,
            total_cols=level.total_cols,
            total_rows=level.total_rows,
        )

    def center_cell(self) -> tuple[int, int]:
        """Choose the open cell closest to the geometric center."""
        blocked = set(self.cells_42)
        cells = (
            (col, row)
            for row in range(self.total_rows)
            for col in range(self.total_cols)
            if (col, row) not in blocked
        )
        center_x = (self.total_cols - 1) / 2
        center_y = (self.total_rows - 1) / 2
        cell = min(
            cells,
            key=lambda xy: (xy[0] - center_x) ** 2 + (xy[1] - center_y) ** 2,
            default=None,
        )
        if cell is None:
            raise MazeLoadError("Maze has no open cells")
        return cell

    def mount(self) -> None:
        self.__maze_container.mount()
        self.__maze.mount()

    def unmount(self) -> None:
        self.__maze_container.unmount()
        self.__maze.unmount()

    @property
    def maze(self) -> Maze:
        return self.__maze

    def draw(self) -> None:
        self.__maze.draw()

    @property
    def total_rows(self) -> int:
        return self.__maze.total_rows

    @property
    def total_cols(self) -> int:
        return self.__maze.total_cols

    def __getitem__(self, index: int) -> list[Cell]:
        return self.__maze.cells[index]

    @property
    def maze_img(self) -> PixelImage:
        return self.__maze.maze

    @property
    def cell_content_size(self) -> int:
        return self.__maze.cell_content_size

    @property
    def cell_size(self) -> int:
        return self.__maze.cell_size

    @property
    def cell_border_size(self) -> int:
        return self.__maze.cell_border_size

    @property
    def cells_42(self) -> list[tuple[int, int]]:
        return self.__maze.cells_42

    @property
    def maze_background(self) -> PixelImage:
        return self.__maze.maze_background

    @property
    def maze_wrapper(self) -> GridImage:
        return self.__maze.maze_wrapper
