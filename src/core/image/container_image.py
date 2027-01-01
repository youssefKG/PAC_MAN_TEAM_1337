from src.mlx.libmlx import RendererType
from typing_extensions import Self
from .base import BaseImage, ImageType
from typing import override


class Container(BaseImage):
    def __init__(
        self,
        /,
        *,
        renderer: RendererType,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        position: tuple[int | float, int | float] | None = None,
    ) -> None:
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
        )

    @override
    def mount(self) -> None:
        for text in self._texts:
            text.mount()

    @override
    def create(self) -> Self:
        return self

    @override
    def unmount(self) -> None:
        for text in self._texts:
            text.unmount()

    @override
    def delete(self) -> None:
        for text in self._texts:
            text.delete()
