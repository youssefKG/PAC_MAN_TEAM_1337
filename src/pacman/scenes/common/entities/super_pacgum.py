from typing import override
from src.core import PixelImage, ImageType, Engine, Vector2, FrameImage
from .entity import Entity

class SuperPacgum(Entity):
    def __init__(
            self,
            engine: Engine,
            parent: PixelImage,
            size: int,
            position: tuple[int, int],
            is_visible: bool=True
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position
        )
        self._path: str
        self.__is_visible: bool = is_visible
        self.__frame_img: FrameImage =  self._engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=self._size,
                height=self._size,
                position=self._position,
                time_per_frame=0.1
        )

    @override
    def position(self) ->  Vector2:
        return self.__frame_img.position


    def update(self, elapsed_time: float) -> None:
        self.__frame_img.update(elapsed_time)
