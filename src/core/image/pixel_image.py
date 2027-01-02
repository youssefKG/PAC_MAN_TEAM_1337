"""Blank image that can be drawn on pixel by pixel."""

from src.mlx.libmlx import (
    RendererType,
    new_image,
    Image,
    set_background_color,
    put_pixel,
    np_put_pixel,
)
from typing_extensions import Self
from typing import override
from .base import BaseImage, ImageType
from src.core.rgb_colors import RgbColors


class PixelImage(BaseImage):
    """Image whose pixels are set from code."""

    def __init__(
        self,
        /,
        *,
        renderer: RendererType,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        position: tuple[int | float, int | float] | None,
    ) -> None:
        """Store the image settings.

        The image itself is allocated later, by ``create``.

        Args:
            renderer: MLX renderer that draws the image.
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            image_type: Kind of image.
            position: ``(x, y)`` position, or None.
            z_index: Currently unused.
        """
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
        )

    @override
    def create(self) -> Self:
        """Allocate the image and add it to the window.

        Returns:
            The image itself.
        """
        self._image: Image = new_image(
            self._renderer, self._width, self._height
        )
        return super().create()

    def set_background_color(self, color: RgbColors) -> None:
        """Fill the background of the image.

        Args:
            color: Background color.
        """
        set_background_color(self._image, color.value)

    def put_pixel(self, x: int, y: int, color: RgbColors) -> None:
        """Set the color of one pixel.

        Args:
            x: Horizontal coordinate within the image.
            y: Vertical coordinate within the image.
            color: Pixel color.
        """
        put_pixel(self._image, x, y, color.value)

    def np_put_pixel(
        self,
        start_x: int,
        end_x: int,
        start_y: int,
        end_y: int,
        color: RgbColors,
    ) -> None:
        """Color a rectangular region of pixels in one operation.

        Args:
            start_x: Left bound of the region.
            end_x: Right bound of the region.
            start_y: Top bound of the region.
            end_y: Bottom bound of the region.
            color: Fill color.
        """
        np_put_pixel(
            self._image,
            self._width,
            self._height,
            start_x,
            end_x,
            start_y,
            end_y,
            color.value,
        )

    def update(self) -> None:
        """Move the on-screen instance to the current position."""
        self._image.contents.instances[0].x = int(self._position.x)
        self._image.contents.instances[0].y = int(self._position.y)
