from src.core import PixelImage, Engine, ImageType, PngImage, RgbColors


class StartOverlay:
    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent

        self.__start_wrapper: PngImage = self.__new_start_wrapper()
        self.__start_background: PixelImage = self.__new_start_background()
        self.__start_background.add_text(
            text=self.__engine.new_text(
                font_size=int(self.__start_background.width * 0.15),
                lettere_spacing=1,
                color=RgbColors.TRANSPARENT_GREEN,
                text="START",
            ),
            position=(0.13, 0.34),
        )

    def mount(self) -> None:
        self.__start_wrapper.mount()
        self.__start_background.mount()

    def unmount(self) -> None:
        self.__start_wrapper.unmount()
        self.__start_background.unmount()

    def update_text(self, text: str) -> None:
        self.__start_background.update_text(
            text=self.__engine.new_text(
                font_size=int(self.__start_background.width * 0.15),
                lettere_spacing=1,
                color=RgbColors.TRANSPARENT_GREEN,
                text=text,
            ),
            position=(0.13, 0.34),
        )

    def __new_start_background(self) -> PixelImage:
        start_background = (
            self.__engine.new_image(
                width=0.773,
                height=0.67,
                image_type=ImageType.PIXEL_IMAGE,
                position=(0.512, 0.51),
            )
            .set_parent(self.__start_wrapper)
            .to_center()
            .create()
        )
        start_background.set_background_color(RgbColors.BLACK_TRANS)
        return start_background

    def __new_start_wrapper(self) -> PngImage:
        return (
            self.__engine.new_image(
                image_type=ImageType.PNG_IMAGE,
                width=0.2,
                height=0.15,
                position=(0.494, 0.5),
                path="src/assests/start_wrapper.png",
            )
            .set_parent(self.__parent)
            .to_center()
            .create()
        )
