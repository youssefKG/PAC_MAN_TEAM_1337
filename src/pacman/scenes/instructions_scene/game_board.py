from src.core import FrameImage, PixelImage, GridImage, Engine, ImageType, RgbColors

class GameBoard:
    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent
        self.__game_board_container: GridImage = self.__new_game_board_container()
        self.__game_board_background: PixelImage = self.__new_game_board_background()
        self.__hearts_container: PixelImage = self.__new_hearts_container()
        self.__hearts: list[FrameImage] = self.__new_hearts()

    def __new_game_board_container(self) -> GridImage:
        return self.__engine.new_image(
            width= .26,
            height=.05,
            image_type=ImageType.GRID_IMAGE,
            row=0,
            col=0,
            total_cols=5,
            total_rows=4,
            path="src/assests/menu/green_menu.png",
            position=(.5, .23),
        ).set_parent(self.__parent).center_x().create()

    def __new_game_board_background(self) -> PixelImage:
        game_board_background: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=0.8,
            height=.78,
            position=(.5, .5),
        ).set_parent(self.__game_board_container).to_center().create()
        game_board_background.set_background_color(RgbColors.RED)
        return game_board_background

    def update(self, elapsed_time: float) -> None:
        [heart.update(elapsed_time) for heart in self.__hearts]

    def __new_hearts(self) -> list[FrameImage]:
        hearts: list[FrameImage] = [
            self.__engine.new_image(
                width=.2,
                height=.7,
                time_per_frame=.1,
                path="src/assests/heart.png",
                frames=6,
                image_type=ImageType.FRAME_IMAGE,
                position=(0.2 * idx, .5)
            )
            .set_parent(self.__hearts_container)
            .to_center()
            .create() for idx in range(5)
        ]
        return hearts

    def __new_hearts_container(self) -> PixelImage:
        hearts_container: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=0.4,
            height=1.,
            position=(.0, .5)
        ).set_parent(self.__game_board_background).center_y().create()
        hearts_container.set_background_color(RgbColors.WHITE)
        return hearts_container
