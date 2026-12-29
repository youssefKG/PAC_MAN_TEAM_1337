from src.core import PixelImage, Engine, ImageType, PngImage, RgbColors


class PausedOverlay:

    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent

        self.__pause_background: PixelImage = self.__new_pause_background()
        self.__pause_background.set_background_color(RgbColors.BLACK_TRANS)
        self.__pause_background.add_text(
            text=self.__engine.new_text(
                font_size=int(self.__pause_background.width * .0333),
                lettere_spacing=0,
                color=RgbColors.WHITE,
                text="",
            ),
            position=(.06, .49)
        )

        self.__is_updated_text: bool = False

    def mount(self) -> None:
        self.__pause_background.mount()

    def unmount(self) -> None:
        self.__pause_background.unmount()

    def __new_pause_background(self) -> PixelImage:
        return self.__engine.new_image(
            width=1.,
            height=1.,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.5, .5),
        ).set_parent(self.__parent).to_center().create()

    def update_text(self, text: str | None = None) -> None:
        self.__pause_background.update_text(
             text=self.__engine.new_text(
                font_size=int(self.__pause_background.width * .0333),
                lettere_spacing=0,
                color=RgbColors.WHITE,
                text=text if text else ""
            ),
            position=(.06, .49)
        )

    @property
    def is_updated_text(self) -> bool:
        return self.__is_updated_text

    @is_updated_text.setter
    def is_updated_text(self, is_updated: bool) -> None:
        self.__is_updated_text = is_updated


