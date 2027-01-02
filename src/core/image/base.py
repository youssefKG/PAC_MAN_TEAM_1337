"""Base classes and types for the images drawn by the engine."""

import sys
from typing_extensions import Self
from enum import Enum, auto
from src.mlx.libmlx import (
    RendererType,
    image_to_window,
    get_monitor_size,
    hide_image,
    display_image,
    toggle_image,
    delete_image,
    Image,
)
from uuid import uuid4
from src.core.vector2 import Vector2
from src.utils import Logger
from src.core.text import Text


class ImageType(Enum):
    """Kinds of images that can be created."""

    FRAME_IMAGE = auto()
    PIXEL_IMAGE = auto()
    GRID_IMAGE = auto()
    PNG_IMAGE = auto()
    CONTAINER = auto()


class BaseImage:
    """Base class for images arranged in a parent-child tree.

    Sizes and coordinates given as ``int`` are in pixels. A ``float``
    is a fraction of the parent's size.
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
        """Store the image settings.

        The size and position are resolved later, by ``set_parent``.

        Args:
            renderer: MLX renderer that draws the image.
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            image_type: Kind of image.
            position: Optional ``(x, y)``. Both must have the same type.
        """
        self._renderer: RendererType = renderer
        self.__temp_width: int | float = width
        self.__temp_height: int | float = height
        self.__temp_position: tuple[int | float, int | float] | None = position
        self._width: int
        self._height: int
        self.image_type: ImageType = image_type
        self._position: Vector2 = Vector2(x=0.0, y=0.0)
        self._parent: "BaseImage | None" = None
        self._texts: list[Text] = list()
        self._childrens: dict[str, BaseImage] = dict()
        self._image: Image
        self.__id: str = str(uuid4())
        self.__has_ben_on_screen: bool = False

    def set_parent(self, parent: "BaseImage | None" = None) -> Self:
        """Attach to a parent and resolve the size and position.

        Without a parent, fractional coordinates are relative to the
        monitor, and fractional sizes resolve to zero.

        Args:
            parent: Parent image, or None for a root image.

        Returns:
            The image itself.
        """
        self._parent = parent
        if self._parent is not None:
            self._parent.add_children(self)
        self.__set_dimensions(
            width=self.__temp_width, height=self.__temp_height, parent=parent
        )
        self.__init_position(
            self.__temp_position
            if self.__temp_position is not None
            else (0, 0)
        )
        return self

    @property
    def id(self) -> str:
        """Unique identifier of the image."""
        return self.__id

    def add_children(self, image: "BaseImage") -> None:
        """Register a child image.

        Args:
            image: Child to add.
        """
        self._childrens[image.id] = image

    def delete_children(self, id: str) -> None:
        """Remove a child from this image, without deleting it.

        Unknown identifiers are ignored.

        Args:
            id: Identifier of the child.
        """
        if id in self._childrens:
            del self._childrens[id]

    def delete_childrens(self) -> None:
        """Delete all descendants, then the image itself."""
        for image in self._childrens.copy().values():
            image.delete_childrens()
        self.delete()

    @property
    def position(self) -> Vector2:
        """Position of the image in pixels."""
        return self._position

    @position.setter
    def position(self, new_position: Vector2) -> None:
        self._position = new_position

    @property
    def width(self) -> int:
        """Width of the image in pixels."""
        return self._width

    @property
    def height(self) -> int:
        """Height of the image in pixels."""
        return self._height

    def mount(self) -> None:
        """Display the image and its texts."""
        display_image(self._image)
        for text in self._texts:
            text.mount()

    def unmount(self) -> None:
        """Hide the image and its texts."""
        hide_image(self._image)
        for text in self._texts:
            text.unmount()

    def __init_position(
        self, coordinates: tuple[int | float, int | float]
    ) -> None:
        """Compute the initial position from the coordinates.

        Args:
            coordinates: ``(x, y)``, both ``int`` or both ``float``.

        Raises:
            SystemExit: If the two coordinates have different types.
        """
        x, y = coordinates
        position: Vector2 = Vector2(x=x, y=y)
        parent: BaseImage | None = self._parent
        if isinstance(x, int) and isinstance(y, int):
            if parent is not None:
                position.add(parent.position)
            self._position = position
        elif isinstance(x, float) and isinstance(y, float):
            if parent is None:
                window_width, window_height = get_monitor_size()
                self._position = Vector2(
                    x=window_width * x, y=window_height * y
                )
            else:
                self._position = Vector2(
                    x=parent.width * x, y=parent.height * y
                )
                self._position.add(parent.position)
        else:
            Logger.error(f"invalid coordinates: {x}, {y}", __name__)
            sys.exit(1)

    def to_center(self) -> Self:
        """Shift the image so its position becomes its center.

        Returns:
            The image itself.
        """
        self._position.add(
            Vector2(x=-(0.5 * self._width), y=-(0.5 * self._height))
        )
        return self

    def center_x(self) -> Self:
        """Shift the image left by half its width.

        Returns:
            The image itself.
        """
        self._position.add(Vector2(x=-(0.5 * self._width), y=0.0))
        return self

    def center_y(self) -> Self:
        """Shift the image up by half its height.

        Returns:
            The image itself.
        """
        self._position.add(Vector2(x=0.0, y=-(self._height * 0.5)))
        return self

    def add_text(
        self, text: Text, position: tuple[int | float, int | float]
    ) -> None:
        """Place a text relative to the image and keep track of it.

        Fractional coordinates are relative to the image's size. Integer
        coordinates are currently ignored.

        Args:
            text: Text to attach.
            position: ``(x, y)``, both ``int`` or both ``float``.

        Raises:
            SystemExit: If the two coordinates have different types.
        """
        x, y = position
        if isinstance(x, int) and isinstance(y, int):
            text.position.add(Vector2(x=self._position.x, y=self._position.y))
        elif isinstance(x, float) and isinstance(y, float):
            text.position.add(Vector2(x=self._width * x, y=self._height * y))
            text.position.add(self._position)
        else:
            Logger.error("invalide coordinates ({x}, {y})", __name__)
            sys.exit(1)
        self._texts.append(text)

    def toggle(self) -> None:
        """Toggle the visibility of the image."""
        toggle_image(self._image)

    def __set_dimensions(
        self,
        *,
        width: float | int,
        height: float | int,
        parent: "BaseImage | None",
    ) -> None:
        """Resolve the width and height in pixels.

        Args:
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            parent: Parent image, if any.
        """
        parent_width: int = 0 if parent is None else parent.width
        parent_height: int = 0 if parent is None else parent.height
        self._width = self.__set_dimension(width, parent_width)
        self._height = self.__set_dimension(height, parent_height)

    def create(self) -> Self:
        """Add the image to the window at its current position.

        Returns:
            The image itself.
        """
        hide_image(self._image)
        image_to_window(
            self._renderer,
            self._image,
            int(self._position.x),
            int(self._position.y),
        )
        return self

    def __set_dimension(self, dim: float | int, parent_dim: int) -> int:
        """Convert a size to pixels.

        Args:
            dim: Size in pixels, or as a fraction of the parent.
            parent_dim: Parent size in pixels.

        Returns:
            The size in pixels.
        """
        if isinstance(dim, int):
            return dim
        else:
            return int(dim * parent_dim)

    def delete(self) -> None:
        """Delete the image and its texts, and detach it from its parent."""
        delete_image(self._renderer, self._image)
        if self._parent is not None:
            self._parent.delete_children(self.id)
        for text in self._texts:
            text.delete()

    def update_text(
        self, text: Text, position: tuple[int | float, int | float]
    ) -> None:
        """Replace all attached texts with a single one and show it.

        Args:
            text: New text.
            position: Position of the text, as in ``add_text``.
        """
        for _text in self._texts:
            _text.delete()
        self._texts.clear()
        self.add_text(text, position)
        text.mount()

    def render(self) -> None:
        """Move the on-screen instance to the current position."""
        self._image.contents.instances[0].x = int(self._position.x)
        self._image.contents.instances[0].y = int(self._position.y)
