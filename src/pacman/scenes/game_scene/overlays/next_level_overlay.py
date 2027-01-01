from src.core import PixelImage, Engine, ImageType, RgbColors


class NextLevelOverlay:
    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent

        self.__next_level_background: PixelImage = (
            self.__new_next_level_background()
        )
        self.__next_level_background.set_background_color(
            RgbColors.BLACK_TRANS
        )
        self.__next_level_background.add_text(
            text=self.__engine.new_text(
                font_size=max(
                    1, int(self.__next_level_background.width * 0.04)
                ),
                lettere_spacing=0,
                color=RgbColors.WHITE,
                text="presss enter to start",
            ).to_center(),
            position=(0.5, 0.5),
        )

    def mount(self) -> None:
        self.__next_level_background.mount()

    def unmount(self) -> None:
        self.__next_level_background.unmount()

    def __new_next_level_background(self) -> PixelImage:
        return (
            self.__engine.new_image(
                width=1.0,
                height=1.0,
                image_type=ImageType.PIXEL_IMAGE,
                position=(0.5, 0.5),
            )
            .set_parent(self.__parent)
            .to_center()
            .create()
        )
