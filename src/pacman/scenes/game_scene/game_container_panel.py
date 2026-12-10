from src.core import Engine, PixelImage, FrameImage, ImageType, GridImage, RgbColors, PngImage
from src.pacman.scenes.common.entities import Coin


class GameContainerPanel:

    def __init__(self, /, *, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__window_width, self.__window_height = self.__engine.window_dimension
        self.__parent: PixelImage = parent

        self.__panel: PngImage = self.__new_panel()
        self.__lives_wrapper: PixelImage = self.__new_lives_wrapper()
        self.__add_number_to_wrapper(self.__lives_wrapper, "000000")
        self.__score_wrapper: PixelImage = self.__new_score_wrapper()
        self.__add_number_to_wrapper(self.__score_wrapper, "000000")
        self.__levels_wrapper: PixelImage = self.__new_levels_wrapper()
        self.__add_number_to_wrapper(self.__levels_wrapper, "000000")

        self.__start_time: float = .0

    def update(self, elapsed_time: float) -> None:
        self.__start_time += elapsed_time
        print("update container panel")
        self.__score_wrapper.update()
        self.__lives_wrapper.update()
        self.__levels_wrapper.update()


    def __add_number_to_wrapper(self, wrapper: PixelImage, text: str) -> None:
        wrapper.add_text(
            text=self.__engine.new_text(
                font_size=25,
                lettere_spacing=1,
                color=RgbColors.WHITE,
                text=text
            ),
            position=(.03, .23)
        )

    def __new_lives_wrapper(self) -> PixelImage:
        panel_background = self.__engine.new_image(
            width=.23,
            height=.188,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.175, .528)
        ).set_parent(self.__panel).to_center().create()
        panel_background.set_background_color(RgbColors.BLACK)
        return panel_background

    def __new_score_wrapper(self) -> PixelImage:
        panel_background = self.__engine.new_image(
            width=.237,
            height=.188,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.50, .528)
        ).set_parent(self.__panel).to_center().create()
        panel_background.set_background_color(RgbColors.BLACK)
        return panel_background

    def __new_levels_wrapper(self) -> PixelImage:
        panel_background = self.__engine.new_image(
            width=.237,
            height=.188,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.823, .528)
        ).set_parent(self.__panel).to_center().create()
        panel_background.set_background_color(RgbColors.BLACK)
        return panel_background


    def __new_panel(self) -> PngImage:
        return self.__engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=.38,
            height=.21,
            path="src/assests/container_panel.png",
            position=(.5, .18),
        ).set_parent(self.__parent).to_center().create()

