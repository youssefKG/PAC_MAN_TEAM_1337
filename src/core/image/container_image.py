"""Invisible image used to group other elements."""

from src.mlx.libmlx import RendererType
from typing_extensions import Self
from .base import BaseImage, ImageType
from typing import override


class Container(BaseImage):
    """Image with no pixels of its own.

    It provides a size and position for child images and holds texts.
    """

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
        """Store the container settings.

        Args:
            renderer: MLX renderer used by the engine.
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            image_type: Kind of image.
            position: Optional ``(x, y)``. Both must have the same type.
        """
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
        )

    @override
    def mount(self) -> None:
        """Display the container's texts."""
        for text in self._texts:
            text.mount()

    @override
    def create(self) -> Self:
        """Do nothing, since there is no image to add to the window.

        Returns:
            The container itself.
        """
        return self

    @override
    def unmount(self) -> None:
        """Hide the container's texts."""
        for text in self._texts:
            text.unmount()

    @override
    def delete(self) -> None:
        """Delete the container's texts."""
        for text in self._texts:
            text.delete()
