from src.mlx.libmlx import RendererType, Image, load_png_image
from .base import BaseImage, ImageType
from typing_extensions import Self
from typing import override

class PngImage(BaseImage):
    def __init__(
        self,
         /,
         *,
        renderer: RendererType,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        path: str,
        position: tuple[int | float, int | float] | None=None,
        z_index: int | None=None,
    ) -> None:
        super().__init__(
                renderer=renderer,
                width=width,
                height=height,
                image_type=image_type,
                position=position,
                z_index=z_index
        )
        self.__path: str = path
        self.__time_passed: float = .0
        self._image: Image

    @override
    def create(self) -> Self:
        self._image = load_png_image(
            renderer=self._renderer,
            path=self.__path,
            width=self._width,
            height=self._height
        )
        return super().create()
