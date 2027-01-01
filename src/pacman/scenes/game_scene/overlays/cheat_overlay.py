from src.core import Container, Engine, ImageType, PixelImage, RgbColors


class CheatOverlay:
    _MAX_LENGTH = 24
    _ERROR_MESSAGE = "Error: missing command"

    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine = engine
        self.__parent = parent
        self.__background = self.__new_background()
        self.__input_box = self.__new_input_box()
        self.__font_size = max(
            1, self.__input_box.width // len(self._ERROR_MESSAGE)
        )
        self.__error = self.__new_error()
        self.__error_visible = False
        self.__command = "/"

    def __new_background(self) -> PixelImage:
        background = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=1.0,
                height=1.0,
                position=(0.0, 0.0),
            )
            .set_parent(self.__parent)
            .create()
        )
        background.set_background_color(RgbColors.BLACK_TRANS)
        return background

    def __new_input_box(self) -> PixelImage:
        width = int(self.__background.width * 0.22)
        right_margin = round(self.__background.width * 0.03)
        box = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=int(width * 0.7),
                height=0.04,
                position=(
                    self.__background.width - int(width * 0.7) - right_margin,
                    self.__background.height // 2,
                ),
            )
            .set_parent(self.__background)
            .center_y()
            .create()
        )
        box.set_background_color(RgbColors.WHITE)
        return box

    def __new_error(self) -> Container:
        error = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=1.0,
                height=1.0,
                position=(0.0, 1.15),
            )
            .set_parent(self.__input_box)
            .create()
        )
        error.add_text(
            text=self.__engine.new_text(
                text=self._ERROR_MESSAGE,
                font_size=self.__font_size,
                lettere_spacing=0,
                color=RgbColors.RED,
            ),
            position=(0.0, 0.0),
        )
        return error

    def mount(self) -> None:
        self.__command = "/"
        self.__background.mount()
        self.__input_box.mount()
        self.__draw_command()

    def unmount(self) -> None:
        self.__hide_error()
        self.__input_box.unmount()
        self.__background.unmount()

    @property
    def command(self) -> str:
        return self.__command

    def add_character(self, character: str) -> None:
        if len(self.__command) < self._MAX_LENGTH:
            self.__command += character.lower()
            self.__draw_command()

    def backspace(self) -> None:
        if len(self.__command) > 1:
            self.__command = self.__command[:-1]
            self.__draw_command()

    def show_error(self) -> None:
        if not self.__error_visible:
            self.__error.mount()
            self.__error_visible = True

    def __hide_error(self) -> None:
        if self.__error_visible:
            self.__error.unmount()
            self.__error_visible = False

    def __draw_command(self) -> None:
        self.__hide_error()
        self.__input_box.update_text(
            text=self.__engine.new_text(
                text=self.__command.upper(),
                font_size=min(
                    self.__font_size,
                    max(
                        1,
                        int(
                            self.__input_box.width * 0.92 / len(self.__command)
                        ),
                    ),
                ),
                lettere_spacing=0,
                color=RgbColors.BLACK,
            ).center_y(),
            position=(0.04, 0.5),
        )
