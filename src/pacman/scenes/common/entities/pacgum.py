from enum import auto, Enum
from typing import override, overload, final, Literal
from .entity import Entity
from src.core import Engine, ImageType, PngImage, Vector2, BaseImage, FrameImage
from abc import ABC



class PacgumType(Enum):
    REGULAR = auto()
    SUPER = auto()


class BasePacgum(Entity, ABC):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: BaseImage,
        position: tuple[int, int],
        size: int,
        is_visible: bool=True,
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
        )
        self.__is_visible: bool = is_visible
        self.__is_eaten: bool = False
        self._pacgum_type: PacgumType

    def set_is_eaten(self, is_eaten: bool = True) -> None:
        self.__is_eaten = is_eaten

    @property
    def gum_type(self) -> PacgumType:
        return self._pacgum_type

    @property
    def is_eaten(self) -> bool:
        return self.__is_eaten

@final
class Pacgum(BasePacgum):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: BaseImage,
        position: tuple[int, int],
        size: int,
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
        self._pacgum_type = PacgumType.REGULAR

    def __new_pacgum(self) -> PngImage:
        return self._engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=self._size,
            height=self._size,
            path="src/assests/Dot.png",
            position=self._position,
            is_visible=self.__is_visible
        ).set_parent(self._parent).create()

    @override
    def position(self) -> Vector2:
        return self._pacgum.position

    def delete(self) -> None:
        self._pacgum.delete()

    def display(self) -> None:
        self._pacgum.display()
    
    def mount(self) -> None:
        self._pacgum.mount()

    def unmount(self) -> None:
        self._pacgum.unmount()

    def hide(self) -> None:
        self._pacgum.hide()



class SuperPacgum(BasePacgum):
    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: BaseImage,
        position: tuple[int, int],
        size: int,
        is_visible: bool=True,
    ) -> None:
        super().__init__(
            engine=engine,
            parent=parent,
            size=size,
            position=position,
        )
        self._path: str
        self.__is_visible: bool = is_visible
        self.__pacgum_type: PacgumType = PacgumType.SUPER
        self.__super_pacgum: FrameImage = self.__new_super_pacgum()

    @override
    def position(self) -> Vector2:
        return self.__super_pacgum.position

    def __new_super_pacgum(self) -> FrameImage:
        return self._engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=self._size,
                height=self._size,
                frames=8,
                time_per_frame=.2,
                position=self._position,
                path="src/assests/frames/BigCoin.png",
                is_visible=self.__is_visible
        ).set_parent(self._parent).create()

    def delete(self) -> None:
        self.__super_pacgum.delete()

    def render(self) -> None:
        self.__super_pacgum.render()

    def display(self) -> None:
        self.__super_pacgum.display()

    def mount(self) -> None:
        self.__super_pacgum.mount()

    def unmount(self) -> None:
        self.__super_pacgum.unmount()


    def hide(self) -> None:
        self.__super_pacgum.hide()

    def display(self) -> None:
        self.__super_pacgum.display()


class PacgumFactory:
    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent

    @overload
    def create(
        self,
        pacgum_type: Literal[PacgumType.SUPER],
        size: int,
        position: tuple[int, int],
        is_visible: bool=True
    ) -> SuperPacgum:
        ...

    @overload
    def create(
        self,
        pacgum_type: Literal[PacgumType.REGULAR],
        size: int,
        position: tuple[int, int],
        is_visible: bool=True
    ) -> Pacgum:
        ...

    def create(
        self,
        pacgum_type: PacgumType,
        size: int,
        position: tuple[int, int],
        is_visible: bool=True
    ) -> Pacgum | SuperPacgum:
        match pacgum_type:
            case PacgumType.REGULAR:
                return Pacgum(
                    engine=self.__engine,
                    parent=self.__parent,
                    position=position,
                    size=size,
                    is_visible=is_visible
                )
            case PacgumType.SUPER:
                return SuperPacgum(
                    engine=self.__engine,
                    parent=self.__parent,
                    position=position,
                    size=size,
                    is_visible=is_visible
                )

    def set_parent(self, new_parent: BaseImage) -> None:
        self.__parent = new_parent
