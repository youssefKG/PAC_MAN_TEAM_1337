from typing import override
from typing_extensions import Self
from src.mlx.libmlx import RendererType, get_image_from_grid_texture, Image
from .base import BaseImage, ImageType

class GridImage(BaseImage):
    def __init__(
        self,
        /,
        *,
        renderer: RendererType,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        position: tuple[int | float, int | float] | None=None,
        total_cols: int,
        total_rows: int,
        col: int,
        row: int,
        path: str,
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
        self.__total_rows: int = total_rows
        self.__total_cols: int = total_cols
        self.__row: int = row
        self.__col: int = col
        self.__path: str = path


    @override
    def create(self) -> Self:
        self._image: Image = get_image_from_grid_texture(
            renderer=self._renderer,
            path=self.__path,
            col=self.__col,
            row=self.__row,
            total_cols=self.__total_cols,
            total_rows=self.__total_rows,
            width=self._width,
            height=self._height
        )
        return super().create()

    def update(self, elapsed_time: float) -> None:
        _ = elapsed_time
