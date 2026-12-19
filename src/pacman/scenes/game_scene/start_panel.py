from src.core import PixelImage, Engine, ImageType, PngImage, RgbColors


class StartPanel:

    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent

        self.__start_wrapper: PngImage = self.__new_start_wrapper()
        self.__start_background: PixelImage = self.__new_start_background()
        self.__start_background.add_text(
            text=self.__engine.new_text(
                font_size=int(self.__start_background.width * .11),
                lettere_spacing=1,
                color=RgbColors.TRANSPARENT_GREEN,
                text="START"
            ),
            position=(.28, .4)
        )

        self.__counter: int = 0
        self.__is_updated: bool = True


    def hide(self) -> None:
        self.__start_wrapper.hide_all()

    def display(self) -> None:
        self.__start_wrapper.display_all()

    def update_text(self, text: str | None) -> None:
        self.__start_background.update_text(
             text=self.__engine.new_text(
                font_size=int(self.__start_background.width * .15),
                lettere_spacing=1,
                color=RgbColors.TRANSPARENT_GREEN,
                text=text if text else ""
            ),
            position=(.13, .34)
        )

    def __new_start_background(self) -> PixelImage:
        start_background = self.__engine.new_image(
            width=.773,
            height=.67,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.512, .51)
        ).set_parent(self.__start_wrapper).to_center().create()
        start_background.set_background_color(RgbColors.BLACK_TRANS)
        return start_background 

    def __new_start_wrapper(self) -> PngImage:
        return self.__engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=.2,
            height=.15,
            position=(.494, .5),
            path="src/assests/start_wrapper.png"
        ).set_parent(self.__parent).to_center().create()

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


