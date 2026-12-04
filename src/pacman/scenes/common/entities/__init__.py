from .pacman import Pacman
from .pacgum import Pacgum
from .direction import Direction
# from .pinky import Pinky
# from .Blin import Pinky
# from src.pacman.scenes.common.entities import Entity, Pacman, Pinky, Blinky, Inky, Clyde

# class Entity:
#     def __init__(
#         self,
#         /,
#         *,
#         engine: Engine,
#         parent: PixelImage | PngImage,
#         size: int,
#         position: tuple[int, int]
#     ) -> None:
#         self._engine: Engine = engine
#         self._parent: PixelImage | PngImage = parent
#         self._size: int = size
#         self._position: tuple[int, int] = position


    # def is_collide(self, entity: 'Entity') -> bool:
    #     _ = entity
    #     return False



__all__ = [
    # "Entity",
    "Pacman",
    "Direction",
    "Pacgum",
    # "Pinky",
    # "Blinky",
    # "Inky",
    # "Clyde",
]
