import math
from abc import ABC, abstractmethod

from src.core import Engine, PixelImage, PngImage, Vector2


class Entity(ABC):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        size: int,
        position: tuple[int, int]
    ) -> None:
        self._engine: Engine = engine
        self._parent: PixelImage | PngImage = parent
        self._size: int = size
        self._position: tuple[int, int] = position


    @abstractmethod
    def position(self) -> Vector2:
        ...

    def is_collide(self, entity: 'Entity') -> bool:
        x: int = int(self.position().x)
        y: int = int(self.position().y)
        entity_position = entity.position()
        entity_x: int = int(entity_position.x)
        entity_y: int = int(entity_position.y)
        if math.dist((x, y), (entity_x, entity_y)) < self._size / 2:
            return True
        return False
