import math
from abc import ABC, abstractmethod

from src.core import Engine, PixelImage, PngImage, Vector2, BaseImage


class Entity(ABC):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: BaseImage,
        size: int,
        position: tuple[int, int]
    ) -> None:
        self._engine: Engine = engine
        self._parent: BaseImage = parent
        self._size: int = size
        self._position: tuple[int, int] = position


    @abstractmethod
    def position(self) -> Vector2:
        ...

    def is_collide(self, entity: 'Entity') -> bool:
        x: int = int(self.position().x)
        y: int = int(self.position().y)
        entity_x, entity_y = int(entity.position().x), int(entity.position().y)
        if math.dist((x, y), (entity_x, entity_y)) < self._size / 2:
            return True
        return False
