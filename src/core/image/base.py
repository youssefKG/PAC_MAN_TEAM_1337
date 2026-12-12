from typing import Protocol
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
    Image
)
from uuid import uuid4
from src.core.vector2 import Vector2
from src.utils import Logger
from src.core.text import Text

class ImageType(Enum):
    FRAME_IMAGE = auto()
    PIXEL_IMAGE = auto()
    GRID_IMAGE = auto()
    PNG_IMAGE = auto()


class ImageInterface(Protocol):
    def set_position(self, position: Vector2) -> None:
        ...

    def move_to(self, /, *,  target: Vector2, dt: float, speed_per_frame_unit: int=1) -> None:
        ...

    def update(self, elapsed_time: float) -> None:
        ...

    @property
    def position(self) -> Vector2:
        ...

class BaseImage:
    def __init__(
            self,
            /,
            *,
            renderer: RendererType,
            width: int | float,
            height: int | float,
            image_type: ImageType,
            position: tuple[int | float, int | float] | None=None,
            is_visible: bool,
            top: int = 0,
            right: int = 0,
            left: int = 0,
            bottom: int = 0,
        ) -> None:
        self._renderer: RendererType = renderer
        self.__temp_width: int | float = width
        self.__temp_height: int | float = height
        self.__temp_position: tuple[int | float, int | float] | None= position
        self._width: int 
        self._height: int
        self.image_type: ImageType = image_type
        self._position: Vector2 = Vector2(x=.0, y=.0)
        self._parent: 'BaseImage | None' = None
        self._texts: list[Text] = list()
        self._childrens: dict[str, BaseImage] = dict()
        self._image: Image
        self.__id: str = str(uuid4())
        self._is_visible: bool = is_visible
        self.__has_ben_on_screen: bool = False

    def set_position(self, position: Vector2) -> None:
        self._position.add(position)

    def set_parent(self, parent: 'BaseImage | None'=None) -> Self:
        self._parent = parent
        if self._parent is not None:
            self._parent.add_children(self)
        self.__set_dimensions(width=self.__temp_width, height=self.__temp_height, parent=parent)
        self.__init_position(self.__temp_position if self.__temp_position is not None else (0, 0))
        return self

    @property
    def id(self) -> str:
        return self.__id

    def add_children(self, image: 'BaseImage') -> None:
        self._childrens[image.id]  = image

    def delete_children(self, id: str) -> None:
        if id in self._childrens:
            del self._childrens[id]

    def move_to(
        self,
        /,
        *,
        target: Vector2,
        dt: float,
        speed_per_frame_unit: int=1
    ) -> None:
        distance_vector: Vector2 = self._position.sub(target)
        distance_vector_normalized: Vector2 = distance_vector.normalize()
        x: float = distance_vector_normalized.x * speed_per_frame_unit * dt
        y: float = distance_vector_normalized.y * speed_per_frame_unit *dt
        self._position.add(
            x=x,
            y=y
        )

    @property
    def position(self) -> Vector2:
        return self._position

    @position.setter
    def position(self, new_position: Vector2) -> None:
        self._position = new_position

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    def mount(self) -> None:
        if self._is_visible:
            display_image(self._image)
        else:
            hide_image(self._image)
        if not self.__has_ben_on_screen:
            image_to_window(
                self._renderer,
                self._image,
                int(self._position.x),
                int(self._position.y)
            )
            self.__has_ben_on_screen = True
        for child_image in self._childrens.values():
            child_image.mount()
        for text in self._texts:
            text.mount()

    def unmount(self) -> None:
        hide_image(self._image)
        for child_image in self._childrens.values():
            child_image.unmount()
        for text in self._texts:
            text.unmount()

    def hide_all(self) -> None:
        for children in self._childrens.values():
            children.hide_all()
        self.hide()
        self._is_visible = False
        for text in self._texts:
            text.hide()

    def hide(self) -> None:
        hide_image(self._image)
        self._is_visible = False

    def display(self) -> None:
        self._is_visible = True
        display_image(self._image)

    def display_all(self) -> None:
        self._is_visible = True
        self.display()
        for children in self._childrens.values():
            children.display_all()
        for text in self._texts:
            text.display()

    def __init_position(self, coordinates: tuple[int | float, int | float]) -> None:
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
                self._position = Vector2(x=window_width * x, y=window_height  * y)
            else:
                self._position = Vector2(x=parent.width * x, y=parent.height * y)
                self._position.add(parent.position)
        else:
            Logger.error(f"invalid coordinates: {x}, {y}", __name__)
            sys.exit(1)

    def to_center(self) -> Self:
        self._position.add(Vector2(x=-(.5 * self._width), y=-(.5 * self._height)))
        return self

    def center_x(self) -> Self:
        self._position.add(Vector2(x=-(.5 * self._width), y=0.))
        return self

    def center_y(self) -> Self:
        self._position.add(Vector2(x=.0, y=-(self._height * .5)))
        return self

    def add_text(self, text: Text, position: tuple[int | float, int | float]) -> None:
        x, y = position
        if isinstance(x, int) and isinstance(y, int):
            text.position.add(Vector2(x=self._position.x, y=self._position.y))
        elif isinstance(x, float) and isinstance(y, float):
            text.position.add(Vector2(x=self._width * x,  y=self._height * y))
            text.position.add(self._position)
        else:
            Logger.error("invalide coordinates ({x}, {y})", __name__)
            sys.exit(1)
        self._texts.append(text)

    def toggle(self) -> None:
        self._is_visible = not self._is_visible
        toggle_image(self._image)

    def __set_dimensions(
        self,
        *,
        width: float | int ,
        height: float | int,
        parent: 'BaseImage | None'
   ) -> None:
        parent_width: int = 0 if parent is None else parent.width
        parent_height: int = 0 if parent is None else parent.height
        self._width = self.__set_dimension(width, parent_width)
        self._height = self.__set_dimension(height, parent_height)

    def create(self) -> Self:
        return self

    def __set_dimension(self, dim: float | int, parent_dim: int) -> int:
        if isinstance(dim, int):
            return dim
        else:
            return int(dim * parent_dim)

    def delete(self) -> None:
        delete_image(self._renderer, self._image)
        if self._parent is not None:
            self._parent.delete_children(self.id)
        for children_image in self._childrens.values():
            children_image.delete()
        for text in self._texts:
            text.delete()

    def update_text(self, text: Text, position: tuple[int | float, int | float]) -> None:
        for _text in self._texts:
            _text.delete()
        self._texts.clear()
        self.add_text(text, position)
        text.mount()

    def update(self, elapsed_time: float) -> None:
        self._image.contents.instances[0].x = int(self._position.x)
        self._image.contents.instances[0].y = int(self._position.y)
