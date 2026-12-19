from src.core import PixelImage, Engine, ImageType, PngImage, RgbColors


class PausePanel:

    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent

        self.__pause_background: PixelImage = self.__new_pause_background()
        self.__pause_background.set_background_color(RgbColors.BLACK_TRANS)
        self.__pause_background.add_text(
            text=self.__engine.new_text(
                font_size=int(self.__pause_background.width * .0333),
                lettere_spacing=0,
                color=RgbColors.TRANSPARENT_GREEN,
                text="",
            ),
            position=(.06, .49)
        )

        self.__counter: int = 0
        self.__is_updated: bool = True

    def hide(self) -> None:
        self.__pause_background.hide_all()

    def display(self) -> None:
        self.__pause_background.display_all()
        self.__pause_background.update_text(
            text=self.__engine.new_text(
                font_size=int(self.__pause_background.width * .0333),
                lettere_spacing=0,
                color=RgbColors.TRANSPARENT_GREEN,
                text="Press enter to continue..."
            ),
            position=(.06, .49)
        )


    def __new_pause_background(self) -> PixelImage:
        return self.__engine.new_image(
            width=1.,
            height=1.,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.5, .5),
            is_visible=False
        ).set_parent(self.__parent).to_center().create()

    def update_text(self, text: str | None = None) -> None:
        self.__pause_background.update_text(
             text=self.__engine.new_text(
                font_size=int(self.__pause_background.width * .0333),
                lettere_spacing=0,
                color=RgbColors.TRANSPARENT_GREEN,
                text=text if text else ""
            ),
            position=(.06, .49)
        )


    @property
    def counter(self) -> int:
        return self.__counter

    @property
    def is_updated(self) -> bool:
        return self.__is_updated

    @counter.setter
    def counter(self, value: int) -> None:
        self.__counter = value

    @is_updated.setter
    def is_updated(self, is_updated: bool) -> None:
        self.__is_updated = is_updated


