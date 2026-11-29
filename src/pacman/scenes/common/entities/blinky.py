from src.core import Engine, PixelImage, PngImage, FrameImage, ImageType
from .ghost import __Ghost
from src.pacman.scenes.common.maze import Maze


class Blinky(__Ghost):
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
            position=position,
            maze=maze,
            speed=speed
        )

