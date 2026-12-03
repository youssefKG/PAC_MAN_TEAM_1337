from src.core import Engine, PixelImage, FrameImage, ImageType, GridImage, RgbColors, PngImage
from .coins import Coin


class GameContainerPanel:

    def __init__(self, /, *, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__window_width, self.__window_height = self.__engine.window_dimension
        print(self.__window_width, self.__window_height)
        self.__parent: PixelImage = parent
        self.__panel_background: PixelImage = self.__new_panel_background()
        self.__panel: GridImage = self.__new_panel()
        # self.__coin_wrapper: PixelImage = self.__new_coin_wrapper()
        self.__coin: FrameImage = self.__new_coin()
        self.__text_coin: PngImage = self.__new_text_coin()
        self.__add_coins_number_to_panel("x012")
        self.__heart: FrameImage = self.__new_heart()
        self.__text_heart: PngImage = self.__new_text_heart()
        self.__add_hearts_number_to_panel("x3")

    def update(self, elapsed_time: float) -> None:
        self.__coin.update(elapsed_time)
        self.__heart.update(elapsed_time)

    def __new_text_heart(self) -> PngImage:
        return self.__engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=.06,
            height=.7,
            path="src/assests/dialogue/dialogue.png",
            position=(.506, .5)
        ).set_parent(self.__panel).to_center().create()

    def __add_hearts_number_to_panel(self, text: str) -> None:
        self.__text_heart.add_text(
            text=self.__engine.new_text(
                font_size=15,
                lettere_spacing=1,
                color=RgbColors.BLACK,
                text=text
            ),
            position=(.04, .28)
        )

    def __new_text_coin(self) -> PngImage:
        return self.__engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=.06,
            height=.7,
            path="src/assests/dialogue/dialogue.png",
            position=(.279, .5)
        ).set_parent(self.__panel_background).to_center().create()

    def __add_coins_number_to_panel(self, text: str) -> None:
        self.__text_coin.add_text(
            text=self.__engine.new_text(
                font_size=15,
                lettere_spacing=1,
                color=RgbColors.BLACK,
                text=text
            ),
            position=(.04, .28)
        )

    def __new_coin(self) -> FrameImage:
        return self.__engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=.05,
            height=.7,
            time_per_frame=.15,
            path="src/assests/frames/coin.png",
            position=(.2, .5),
            frames=8
        ).set_parent(self.__panel).to_center().create()

    def __new_heart(self) -> FrameImage:
        return self.__engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=.05,
            height=.7,
            time_per_frame=.2,
            path="src/assests/frames/heart.png",
            position=(.45, .5),
            frames=5
        ).set_parent(self.__panel).to_center().create()

    # def __new_coin(self) -> Coin:
    #     return Coin(
    #         engine=self.__engine,
    #         parent=self.__panel_background,
    #         position=(0, 0),
    #         size=30,
    #     )

    def __new_panel_background(self) -> PixelImage:
        panel_background = self.__engine.new_image(
            width=.6,
            height=.05,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.5, .13)
        ).set_parent(self.__parent).to_center().create()
        panel_background.set_background_color(RgbColors.WHITE)
        return panel_background

    def __new_panel(self) -> GridImage:
        return self.__engine.new_image(
            image_type=ImageType.GRID_IMAGE,
            width=.90,
            height=.99,
            row=1,
            col=1,
            total_rows=4,
            total_cols=5,
            path="src/assests/menu/green_menu.png",
            position=(.5, .5),
        ).set_parent(self.__panel_background).to_center().create()

    # def __new_coin(self) -> FrameImage:
    #     return self._engine,new_image(
    #         image_type=ImageType.GRID_IMAGE,
    #         width=self._size * 2,
    #         height=self._size * 2,
    #         path=self._path,
    #         time_per_frame=.1,
    #         position=self._position,
    #         frames=5
    #     )
    #
    # def __new_heart(self) -> FrameImage:
    #     return self._engine.new_image(
    #         image_type=ImageType.GRID_IMAGE,
    #         width=self._size * 2,
    #         height=self._size * 2,
    #         path=self._path,
    #         time_per_frame=.1,
    #         position=self._position,
    #         frames=5
    #     ).set_parent(self._parent).create()
    #
    # pass

