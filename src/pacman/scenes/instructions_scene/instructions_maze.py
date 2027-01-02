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

TOTAL_ROWS = 10
TOTAL_COLS = 10


class InstructionsMaze:
    _SHAKING_TIME: float = 0.5

    def __init__(
        self,
        *,
        engine: Engine,
        parent: BaseImage,
        maze_generator: MazeGenerator,
    ) -> None:
        self.__parent: BaseImage = parent
        self.__engine: Engine = engine
        self.__maze_generator: MazeGenerator = maze_generator
        self.__maze_container: Container = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=0.68,
                height=0.68,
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
        return TOTAL_ROWS

    @property
    def total_cols(self) -> int:
        return TOTAL_COLS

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
    def maze_background(self) -> Container:
        return self.__maze.maze_background

    @property
    def maze_wrapper(self) -> GridImage:
        return self.__maze.maze_wrapper

    def shake(self) -> None:
        self.__time_passed = 0.0

    def update(self) -> None:
        if self.__time_passed < self._SHAKING_TIME:
            self.__shaking_space *= -1
            self.__maze.move(x=self.__shaking_space, y=self.__shaking_space)
            self.__time_passed += self.__engine.delta_time
            if self.__time_passed >= self._SHAKING_TIME:
                self.__maze.reset_position()

    def is_shaking(self) -> bool:
        return self.__time_passed < self._SHAKING_TIME

    def render(self) -> None:
        self.__maze.render()
