from typing import override
from .entity import Entity
from src.core import Engine, PixelImage, PngImage, FrameImage, ImageType, Vector2



class Heart(Entity):

    def __init__(
        self,
        /, *,
        engine: Engine,
        parent: PixelImage | PngImage,
        position: tuple[int, int],
        size: int,
    ) -> None:
        self._path: str = "src/assests/frames/heart.png"
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position
        )
        self.__heart: FrameImage = self.__new_heart()


    def __new_heart(self) -> FrameImage:
        return self._engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=self._size * 2,
            height=self._size * 2,
            path=self._path,
            time_per_frame=.1,
            position=self._position,
            frames=5
        ).set_parent(self._parent).create()

    def update(self, elapsed_time: float) -> None:
        self.__heart.update(elapsed_time)

    @override
    def position(self) -> Vector2:
        return self.__heart.position
