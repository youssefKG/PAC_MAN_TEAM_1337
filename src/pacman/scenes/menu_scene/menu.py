from enum import Enum, auto
from typing import Literal, TypeAlias, Annotated
from src.core import (
    ImageType,
    GridImage,
    PixelImage,
    RgbColors,
    Engine,
    Container,
    BaseImage,
)
from src.core import Key, EventContainer


class MenuButtonType(Enum):
    PLAY = auto()
    HIGH_SCORES = auto()
    INSTRUCTIONS = auto()
    QUIT = auto()


Button: TypeAlias = tuple[Annotated[str, "button title"], MenuButtonType]


BUTTON_WIDTH = 0.75
BUTTON_HEIGHT = 0.23


class MenuButton:
    __BUTTON_LAYOUT_PATH = "src/assests/menu/green_menu.png"
    __BUTTON_LAYOUT_COL = 3
    __BUTTON_LAYOUT_ROW = 3
    __BUTTON_LAYOUT_TOTAL_COLS = 5
    __BUTTON_LAYOUT_TOTAL_ROWS = 4

    def __init__(
        self,
        /,
        *,
        engine: Engine,
        position: tuple[int | float, int | float],
        parent: PixelImage,
        title: str,
        type: MenuButtonType,
        width: float,
        background_visibility: bool = True,
        height: float,
    ) -> None:
        self.__engine: Engine = engine
        self.__type: MenuButtonType = type
        self.__title: str = title
        self.__parent: PixelImage = parent
        self.__background_visiblity: bool = background_visibility
        self.__button_container: GridImage = (
            self.__engine.new_image(
                width=width,
                height=height,
                image_type=ImageType.GRID_IMAGE,
                row=self.__BUTTON_LAYOUT_ROW,
                col=self.__BUTTON_LAYOUT_COL,
                total_cols=self.__BUTTON_LAYOUT_TOTAL_COLS,
                total_rows=self.__BUTTON_LAYOUT_TOTAL_ROWS,
                path=self.__BUTTON_LAYOUT_PATH,
                position=position,
            )
            .set_parent(parent)
            .center_x()
            .create()
        )
        self.__button_background: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.78,
                height=0.85,
                position=(0.5, 0.5),
            )
            .set_parent(self.__button_container)
            .to_center()
            .create()
        )
        self.__text_container: Container = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=0.78,
                height=0.85,
                position=(0.5, 0.5),
            )
            .set_parent(self.__button_container)
            .to_center()
            .create()
        )
        self.__text_container.add_text(
            text=self.__engine.new_text(
                text=self.__title,
                lettere_spacing=0,
                font_size=int(self.__button_background.width * 0.06),
                color=RgbColors.WHITE,
            ).to_center(),
            position=(0.5, 0.5),
        )
        self.__button_background.set_background_color(
            RgbColors.TRANSPARENT_GREEN
        )

    def toggle_background(self) -> None:
        if not self.__background_visiblity:
            self.__button_background.mount()
        else:
            self.__button_background.unmount()
        self.__background_visiblity = not self.__background_visiblity

    def mount(self) -> None:
        self.__button_container.mount()
        if self.__background_visiblity:
            self.__button_background.mount()
        self.__text_container.mount()

    def unmount(self) -> None:
        self.__button_container.unmount()
        self.__button_background.unmount()
        self.__text_container.unmount()

    def delete(self) -> None:
        self.__button_container.delete()
        self.__button_background.delete()
        self.__text_container.delete()

    @property
    def type(self) -> MenuButtonType:
        return self.__type


class Menu:
    __BUTTONS: list[Button] = [
        ("PLAY", MenuButtonType.PLAY),
        ("INSTRUCTIONS", MenuButtonType.INSTRUCTIONS),
        ("HIGH SCORES", MenuButtonType.HIGH_SCORES),
        ("QUIT", MenuButtonType.QUIT),
    ]

    def __init__(
        self,
        *,
        parent: BaseImage,
        engine: Engine,
        event_container: EventContainer,
    ) -> None:
        self._engine: Engine = engine
        self.__event_container: EventContainer = event_container
        self.__parent: BaseImage = parent
        self.__menu_wrapper: GridImage = self.__new_menu_wrapper()
        self.__menu_background: PixelImage = self.__new_menu_background()
        self.__menu_buttons: list[MenuButton] = self.__new_menu_buttons()
        self.__current_active_button_idx: int = 0

    def __new_menu_background(self) -> PixelImage:
        menu_background: PixelImage = (
            self._engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.7,
                height=0.7,
                position=(0.5, 0.5),
            )
            .set_parent(self.__menu_wrapper)
            .to_center()
            .create()
        )
        menu_background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return menu_background

    def __new_menu_wrapper(self) -> GridImage:
        return (
            self._engine.new_image(
                width=0.25,
                height=0.45,
                image_type=ImageType.GRID_IMAGE,
                row=3,
                col=4,
                total_cols=5,
                total_rows=4,
                path="src/assests/menu/green_menu.png",
                position=(0.5, 0.5),
            )
            .set_parent(self.__parent)
            .to_center()
            .create()
        )

    def __new_menu_buttons(self) -> list[MenuButton]:
        button_height: float = 1 / len(self.__BUTTONS)
        return [
            MenuButton(
                engine=self._engine,
                parent=self.__menu_background,
                position=(0.5, button_height * idx),
                title=title,
                width=BUTTON_WIDTH,
                background_visibility=True if idx == 0 else False,
                height=button_height,
                type=button_type,
            )
            for idx, (title, button_type) in enumerate(self.__BUTTONS)
        ]

    @property
    def active_button(self) -> MenuButtonType:
        return self.__menu_buttons[self.__current_active_button_idx].type

    def on_change(self, pressed_key: Literal[Key.UP, Key.DOWN]) -> None:
        self.__menu_buttons[
            self.__current_active_button_idx
        ].toggle_background()
        match pressed_key:
            case Key.DOWN:
                if (
                    self.__current_active_button_idx
                    == len(self.__menu_buttons) - 1
                ):
                    self.__current_active_button_idx = 0
                else:
                    self.__current_active_button_idx += 1
            case Key.UP:
                if self.__current_active_button_idx == 0:
                    self.__current_active_button_idx = (
                        len(self.__menu_buttons) - 1
                    )
                else:
                    self.__current_active_button_idx -= 1
        self.__menu_buttons[
            self.__current_active_button_idx
        ].toggle_background()

    def mount(self) -> None:
        self.__menu_wrapper.mount()
        self.__menu_background.mount()
        for button in self.__menu_buttons:
            button.mount()

    def delete(self) -> None:
        self.__menu_wrapper.delete()
        self.__menu_wrapper.delete()
        self.__menu_background.delete()
        for button in self.__menu_buttons:
            button.delete()

    def unmount(self) -> None:
        self.__menu_wrapper.unmount()
        self.__menu_background.unmount()
        for button in self.__menu_buttons:
            button.unmount()
