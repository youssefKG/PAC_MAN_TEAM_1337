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
            is_visible: bool,
    ) -> None:
        super().__init__(
                renderer=renderer,
                width=width,
                height=height,
                image_type=image_type,
                position=position,
                is_visible=is_visible
        )
        self.__path: str = path
        self.__time_passed: float = .0
        self._image: Image

    # @override
    # def mount(self) -> None:
    #     image_to_window(self._renderer, self._image, int(self._position.x), int(self._position.y))
    #     for child_image in self._childrens:
    #         child_image.mount()
    #     for text in self._texts:
    #         text.to_window()

    @override
    def create(self) -> Self:
        self._image = load_png_image(
            renderer=self._renderer,
            path=self.__path,
            width=self._width,
            height=self._height
        )
        return self

        
