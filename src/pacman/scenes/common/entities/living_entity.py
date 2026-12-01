from src.core import Engine, PixelImage, PngImage
from .entity import Entity
from src.pacman.scenes.common.maze import Maze
from src.enums import Direction


class LivingEntity(Entity):

    MIN_DISTANCE: int = 5
    SPEED: int = 1

    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        size: int,
        position: tuple[int, int],
        maze: Maze,
        speed: int = 90
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position
        )
        self._maze: Maze = maze
        self._speed: int = speed

        self._direction: Direction | None = None
        self._next_direction: Direction | None = None



