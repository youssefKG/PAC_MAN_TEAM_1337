"""Image taken from one cell of a grid texture."""

from typing import override
from typing_extensions import Self
from src.mlx.libmlx import RendererType, get_image_from_grid_texture, Image
from .base import BaseImage, ImageType


class GridImage(BaseImage):
    """Static image cut from a texture arranged as a grid."""

    def __init__(
        self,
        /,
        *,
        renderer: RendererType,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        position: tuple[int | float, int | float] | None = None,
        total_cols: int,
        total_rows: int,
        col: int,
        row: int,
        path: str,
        z_index: int | None = None,
    ) -> None:
        """Store the image and grid settings.

        The texture is loaded later, by ``create``.

        Args:
            renderer: MLX renderer that draws the image.
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            image_type: Kind of image.
            position: Optional ``(x, y)``. Both must have the same type.
            total_cols: Number of columns in the grid.
            total_rows: Number of rows in the grid.
            col: Column of the cell to use.
            row: Row of the cell to use.
            path: Path of the grid texture file.
            z_index: Currently unused.
        """
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
        )
        self.__total_rows: int = total_rows
        self.__total_cols: int = total_cols
        self.__row: int = row
        self.__col: int = col
        self.__path: str = path

    @override
    def create(self) -> Self:
        """Load the grid cell and add it to the window.

        Returns:
            The image itself.
        """
        self._image: Image = get_image_from_grid_texture(
            renderer=self._renderer,
            path=self.__path,
            col=self.__col,
            row=self.__row,
            total_cols=self.__total_cols,
            total_rows=self.__total_rows,
            width=self._width,
            height=self._height,
        )
        return super().create()
