"""Static image loaded from a PNG file."""

from src.mlx.libmlx import RendererType, Image, load_png_image
from .base import BaseImage, ImageType
from typing_extensions import Self
from typing import override


class PngImage(BaseImage):
    """Image whose pixels come from a PNG file."""

    def __init__(
        self,
        /,
        *,
        renderer: RendererType,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        path: str,
        position: tuple[int | float, int | float] | None = None,
    ) -> None:
        """Store the image settings.

        The file is loaded later, by ``create``.

        Args:
            renderer: MLX renderer that draws the image.
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            image_type: Kind of image.
            path: Path of the PNG file.
            position: Optional ``(x, y)``. Both must have the same type.
            z_index: Currently unused.
        """
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
        )
        self.__path: str = path
        self.__time_passed: float = 0.0
        self._image: Image

    @override
    def create(self) -> Self:
        """Load the PNG file and add the image to the window.

        Returns:
            The image itself.
        """
        self._image = load_png_image(
            renderer=self._renderer,
            path=self.__path,
            width=self._width,
            height=self._height,
        )
        return super().create()
