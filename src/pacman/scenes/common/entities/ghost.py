from src.pacman.scenes.common.entities.living_entity import LivingEntity
from src.core import Engine, PixelImage, PngImage
from src.pacman.scenes.common.maze import Maze


class __Ghost(LivingEntity):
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
        # self._last_decision_cell: 

