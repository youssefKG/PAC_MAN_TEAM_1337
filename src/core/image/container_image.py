from src.mlx.libmlx import RendererType #close_window
from typing_extensions import Self
# from src.utils import Logger
from .base import BaseImage, ImageType
# from src.core.text import Text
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
        position: tuple[int | float, int | float] | None=None,
        z_index: int | None=None
    ) -> None:
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
            z_index=z_index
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

    # @override
    # def update_text(self, text: Text, position: tuple[int | float, int | float]) -> None:
    #     _ = text
    #     _ = position
    #     Logger.error("Cannot update text to container image", __name__)
    #     close_window(self._renderer)
    #
    # @override
    # def add_text(self, text: Text, position: tuple[int | float, int | float]) -> None:
    #     _, _ = text, position
    #     Logger.error("Cannot add text to container image", __name__)
    #     close_window(self._renderer)
