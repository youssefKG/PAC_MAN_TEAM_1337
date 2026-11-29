from src.core import Engine, PixelImage, PngImage


class Entity:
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

