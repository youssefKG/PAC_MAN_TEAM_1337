from src.core import PixelImage, Engine, RgbColors, ImageType


class PlayersLeaderboardTableHeader:
    def __init__(self, *, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent
        self.__players_score_table_header_background: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=1.0,
                height=0.09,
                position=(0.5, 0.0),
            )
            .set_parent(self.__parent)
            .center_x()
            .create()
        )
        self.__players_score_table_header_background.set_background_color(
            RgbColors.GREEN
        )
        self.__players_score_table_header_background.add_text(
            text=self.__engine.new_text(
                text="RANK",
                color=RgbColors.WHITE,
                font_size=int(
                    self.__players_score_table_header_background.height * 0.3
                ),
                lettere_spacing=3,
            ).center_y(),
            position=(0.02, 0.5),
        )
        self.__players_score_table_header_background.add_text(
            text=self.__engine.new_text(
                text="NAMES",
                color=RgbColors.WHITE,
                font_size=int(
                    self.__players_score_table_header_background.height * 0.3
                ),
                lettere_spacing=3,
            ).center_y(),
            position=(0.2, 0.5),
        )
        self.__players_score_table_header_background.add_text(
            text=self.__engine.new_text(
                text="POINTS",
                color=RgbColors.WHITE,
                font_size=int(
                    self.__players_score_table_header_background.height * 0.3
                ),
                lettere_spacing=3,
            ).center_y(),
            position=(0.8, 0.5),
        )

    def mount(self) -> None:
        self.__players_score_table_header_background.mount()

    def unmount(self) -> None:
        self.__players_score_table_header_background.unmount()

    def delete(self) -> None:
        self.__players_score_table_header_background.delete()
