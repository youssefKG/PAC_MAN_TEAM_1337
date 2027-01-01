from src.core import PixelImage, Engine, ImageType, RgbColors


class PausedOverlay:
    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent

        self.__pause_background: PixelImage = self.__new_pause_background()
        self.__pause_background.set_background_color(RgbColors.BLACK_TRANS)
        for label, y in (("ENTER TO RESUME", 0.44), ("ESC FOR MENU", 0.56)):
            self.__pause_background.add_text(
                text=engine.new_text(
                    font_size=max(1, int(parent.width * 0.033)),
                    lettere_spacing=0,
                    color=RgbColors.WHITE,
                    text=label,
                ).to_center(),
                position=(0.5, y),
            )

    def mount(self) -> None:
        self.__pause_background.mount()

    def unmount(self) -> None:
        self.__pause_background.unmount()

    def __new_pause_background(self) -> PixelImage:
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
