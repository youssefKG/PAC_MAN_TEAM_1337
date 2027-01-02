from typing import Literal, TypeAlias
from src.core import (
    Engine,
    BaseImage,
    RgbColors,
    PixelImage,
    ImageType,
    FrameImage,
    GridImage,
    PngImage,
    Container,
)
from .instructions_state import TutorialStep
from enum import Enum, auto

FIRE_WORK_FRAME_NUM = 29


class ResultButtonType(Enum):
    RESTART = auto()
    BACK_TO_MENU = auto()


class ResultStatus(Enum):
    VICTORY = auto()
    DEFEAT = auto()


_VICTORY_TITLE = "You Did It!"
_VICTORY_MESSAGE = "Great job!\nYou conquered the challenge!\nKeep going!"

_DEFEAT_TITLE = "Almost There!"
_DEFEAT_MESSAGE = (
    "Oops! You lost this round.\nDon't stop now!\nGive it another try!"
)

Status: TypeAlias = Literal[TutorialStep.DEFEAT, TutorialStep.VICTORY]


class ResultButton:
    def __init__(
        self,
        *,
        engine: Engine,
        parent: BaseImage,
        position: tuple[int | float, int | float],
        title: str,
        width: float = 0.4,
        height: float = 0.4,
        status: Status,
        is_active: bool = False,
    ) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__status: Status = status
        self.__position: tuple[int | float, int | float] = position
        self.__is_active: bool = is_active
        self.__title: str = title
        self.__width: float = width
        self.__height: float = height
        self.__container: GridImage = self.__new_container()
        self.__background: PixelImage = self.__new_background()
        self.__text_container: Container = self.__new_text_container()
        self.__is_background_mounted: bool = False

    def __new_container(self) -> GridImage:
        return (
            self.__engine.new_image(
                image_type=ImageType.GRID_IMAGE,
                width=self.__width,
                height=self.__height,
                path="src/assests/grid/green_menu.png",
                total_rows=4,
                total_cols=5,
                row=3,
                col=2,
                position=self.__position,
            )
            .set_parent(self.__parent)
            .center_x()
            .create()
        )

    def __new_text_container(self) -> Container:
        text_container: Container = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=1.0,
                height=1.0,
                position=(0.5, 0.5),
            )
            .set_parent(self.__background)
            .to_center()
            .create()
        )
        text_container.add_text(
            text=self.__engine.new_text(
                font_size=int(text_container.width * 0.08),
                lettere_spacing=0,
                text=self.__title,
                color=RgbColors.WHITE,
            ).to_center(),
            position=(0.5, 0.5),
        )
        return text_container

    def __new_background(self) -> PixelImage:
        background: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                height=0.75,
                width=0.75,
                position=(0.5, 0.5),
            )
            .set_parent(self.__container)
            .to_center()
            .create()
        )
        background.set_background_color(
            RgbColors.GREEN
            if self.__status == TutorialStep.VICTORY
            else RgbColors.RED
        )
        return background

    def set_background_color(self, color: RgbColors) -> None:
        self.__background.set_background_color(color)

    def mount(self) -> None:
        self.__container.mount()
        self.__text_container.mount()

    def unmount(self) -> None:
        self.__container.unmount()
        self.__background.unmount()
        self.__text_container.unmount()

    def toggle_background(self) -> None:
        if not self.__is_background_mounted:
            self.__background.mount()
        else:
            self.__background.unmount()
        self.__is_background_mounted = not self.__is_background_mounted

    def delete(self) -> None:
        self.__container.delete()
        self.__background.delete()
        self.__text_container.delete()


class Message:
    def __init__(
        self,
        engine: Engine,
        parent: BaseImage,
        message: str,
        color: RgbColors,
        status: Literal[TutorialStep.VICTORY, TutorialStep.DEFEAT],
    ) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__status: Status = status
        self.__color: RgbColors = color
        self.__message: str = message
        self.__container: PngImage = self.__new_container()

    def __new_container(self) -> PngImage:
        container: PngImage = (
            self.__engine.new_image(
                image_type=ImageType.PNG_IMAGE,
                width=0.84,
                height=0.1,
                position=(0.5, 0.35),
                path=(
                    "src/assests/dialogue/dialogue_green.png"
                    if self.__status == TutorialStep.VICTORY
                    else "src/assests/dialogue/dialogue_red.png"
                ),
            )
            .set_parent(self.__parent)
            .to_center()
            .create()
        )
        container.add_text(
            text=self.__engine.new_text(
                text=(
                    _VICTORY_TITLE
                    if self.__status == TutorialStep.VICTORY
                    else _DEFEAT_TITLE
                ),
                font_size=int(container.width * 0.06),
                lettere_spacing=0,
                color=RgbColors.WHITE,
            ).to_center(),
            position=(0.5, 0.5),
        )
        return container

    def mount(self) -> None:
        self.__container.mount()

    def unmount(self) -> None:
        self.__container.unmount()

    def delete(self) -> None:
        self.__container.delete()


class ResultComponent:
    def __init__(
        self, engine: Engine, parent: BaseImage, status: Status
    ) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__container: Container = self.__new_container()
        self.__background: PixelImage = self.__new_background()
        self.__fire_work: FrameImage = self.__new_fire_work()
        self.__status: Status = status
        self.__restart_button: ResultButton = ResultButton(
            engine=self.__engine,
            parent=self.__background,
            title="Restart",
            width=0.40,
            height=0.12,
            position=(0.5, 0.45),
            status=self.__status,
            is_active=True,
        )
        self.__back_to_menu_button: ResultButton = ResultButton(
            engine=self.__engine,
            parent=self.__background,
            title="BACK TO MENU",
            width=0.42,
            height=0.12,
            position=(0.5, 0.56),
            status=self.__status,
            is_active=False,
        )
        self.__message: Message = Message(
            engine=self.__engine,
            parent=self.__background,
            message="CONGRATULATIONS",
            color=RgbColors.RED,
            status=self.__status,
        )
        self.__active_button: ResultButtonType = ResultButtonType.RESTART

    def __new_container(self) -> Container:
        background: Container = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=1.0,
                height=1.0,
                position=(0.0, 0.0),
            )
            .set_parent(self.__parent)
            .create()
        )
        return background

    def __new_background(self) -> PixelImage:
        background: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=1.0,
                height=1.0,
                position=(0.0, 0.0),
            )
            .set_parent(self.__container)
            .create()
        )
        background.set_background_color(RgbColors.BLACK_TRANS)
        return background

    def __new_fire_work(self) -> FrameImage:
        return (
            self.__engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=1.0,
                height=1.0,
                position=(0.0, 0.0),
                frames=29,
                time_per_frame=0.06,
                path="src/assests/frames/fire_work.png",
            )
            .set_parent(self.__background)
            .create()
        )

    def render(self) -> None:
        if self.__status == TutorialStep.VICTORY:
            self.__fire_work.render()

    def status(self) -> Status:
        return self.__status

    def mount(self) -> None:
        self.__restart_button.toggle_background()
        self.__container.mount()
        self.__fire_work.mount()
        self.__background.mount()
        self.__restart_button.mount()
        self.__back_to_menu_button.mount()
        self.__message.mount()

    def unmount(self) -> None:
        self.__container.unmount()
        self.__fire_work.unmount()
        self.__background.unmount()
        self.__message.unmount()
        self.__restart_button.unmount()
        self.__back_to_menu_button.unmount()

    def change_active_button(self) -> None:
        match self.__active_button:
            case ResultButtonType.RESTART:
                self.__active_button = ResultButtonType.BACK_TO_MENU
            case ResultButtonType.BACK_TO_MENU:
                self.__active_button = ResultButtonType.RESTART
        self.__restart_button.toggle_background()
        self.__back_to_menu_button.toggle_background()

    @property
    def active_button(self) -> ResultButtonType:
        return self.__active_button

    def delete(self) -> None:
        self.__container.delete()
        self.__fire_work.delete()
        self.__background.delete()
        self.__restart_button.delete()
        self.__back_to_menu_button.delete()
        self.__message.delete()
