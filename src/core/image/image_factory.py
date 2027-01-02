"""Factory that builds the image classes used by the engine."""

from src.mlx.libmlx import (
    RendererType,
)
from .pixel_image import PixelImage
from .grid_image import GridImage
from .frame_image import FrameImage
from .container_image import Container
from .base import ImageType
from .png_image import PngImage

_DEFAULT_IMAGE_WIDTH = 100

_DEFAULT_IMAGE_HEIGHT = 100


class ImageFactory:
    """Create images that share the same renderer."""

    def __init__(self, renderer: RendererType) -> None:
        """Store the renderer passed to every new image.

        Args:
            renderer: MLX renderer that draws the images.
        """
        self.__renderer: RendererType = renderer

    def __call__(
        self,
        image_type: ImageType = ImageType.PIXEL_IMAGE,
        width: int | float = _DEFAULT_IMAGE_WIDTH,
        height: int | float = _DEFAULT_IMAGE_HEIGHT,
        frames: int = 1,
        path: str = "",
        time_per_frame: float = 0.0,
        row: int = 1,
        col: int = 1,
        total_cols: int = 1,
        total_rows: int = 1,
        position: tuple[int | float, int | float] | None = None,
        reverse: bool = False,
    ) -> FrameImage | GridImage | PngImage | PixelImage | Container:
        """Build an image of the requested type.

        Arguments that do not apply to ``image_type`` are ignored. The
        image is returned without calling ``set_parent`` or ``create``.

        Args:
            image_type: Kind of image to build.
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            frames: Number of frames (frame images).
            path: Source file (frame, grid and PNG images).
            time_per_frame: Seconds per frame (frame images).
            row: Row of the cell to use (grid images).
            col: Column of the cell to use (grid images).
            total_cols: Number of grid columns (grid images).
            total_rows: Number of grid rows (grid images).
            position: Optional ``(x, y)`` position.
            reverse: Play the frames backwards (frame images).

        Returns:
            The new image, whose class matches ``image_type``.
        """
        match image_type:
            case ImageType.FRAME_IMAGE:
                return FrameImage(
                    renderer=self.__renderer,
                    width=width,
                    height=height,
                    image_type=image_type,
                    frames=frames,
                    path=path,
                    time_per_frame=time_per_frame,
                    position=position,
                    reverse=reverse,
                )
            case ImageType.PIXEL_IMAGE:
                return PixelImage(
                    renderer=self.__renderer,
                    width=width,
                    height=height,
                    image_type=image_type,
                    position=position,
                )
            case ImageType.GRID_IMAGE:
                return GridImage(
                    renderer=self.__renderer,
                    width=width,
                    height=height,
                    image_type=image_type,
                    row=row,
                    col=col,
                    total_rows=total_rows,
                    total_cols=total_cols,
                    path=path,
                    position=position,
                )
            case ImageType.PNG_IMAGE:
                return PngImage(
                    renderer=self.__renderer,
                    width=width,
                    height=height,
                    image_type=image_type,
                    path=path,
                    position=position,
                )
            case ImageType.CONTAINER:
                return Container(
                    renderer=self.__renderer,
                    width=width,
                    height=height,
                    image_type=image_type,
                    position=position,
                )
