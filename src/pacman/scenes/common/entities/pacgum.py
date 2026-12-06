from typing import override
from .entity import Entity
from src.core import Engine, ImageType, PngImage, PixelImage, Vector2
from ..maze import Maze

class Pacgum(Entity):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: PixelImage | PngImage,
        position: tuple[int, int],
        size: int,
        speed: int=90,
        maze: Maze,
        is_visible: bool=True
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
        )
        self._path: str
        self.__is_visible: bool = is_visible
        self._pacgum: PngImage = self.__new_pacgum()
        self._maze: Maze = maze

    def __new_pacgum(self) -> PngImage:
        return self._engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=self._size,
            height=self._size,
            path="src/assests/Dot.png",
            position=self._position,
            is_visible=self.__is_visible
        ).set_parent(self._parent).create()

    def update(self, elapsed_time: float) -> None:
        self._pacgum.update(elapsed_time)

    @override
    def position(self) -> Vector2:
        return self._pacgum.position

    def delete(self) -> None:
        self._pacgum.delete()

    def display(self) -> None:
        self._pacgum.display()
