from typing import Annotated
from src.core import (
    Engine,
    ImageType,
    PixelImage,
    GridImage,
    RgbColors,
    PngImage,
    BaseImage,
)
from .player_score_row import PlayerScoreRow
from src.pacman.game_state import GameStateManager
from src.pacman.validation_models import PlayerScoreModel
from .players_leaderboard_table_header import PlayersLeaderboardTableHeader


class PlayersLeaderboardRows:
    __TOTAL_ROWS: int = 11
    __PLAYER_SCORE_ROW_HEIGHT: float = 1 / __TOTAL_ROWS

    def __init__(
        self,
        engine: Engine,
        players_score: list[PlayerScoreModel],
        parent: BaseImage,
    ) -> None:
        self.__players_score: list[PlayerScoreModel] = players_score[:10]
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__players_scores_ui: dict[
            Annotated[str, "player id"], PlayerScoreRow
        ] = self.__new_players_score_rows()

    def __new_players_score_rows(
        self,
    ) -> dict[Annotated[str, "player id"], PlayerScoreRow]:
        players_score_rows: dict[
            Annotated[str, "player id"], PlayerScoreRow
        ] = dict()
        for rank, player_score in enumerate(self.__players_score):
            players_score_rows[str(rank)] = PlayerScoreRow(
                engine=self.__engine,
                player_score=player_score,
                position=(
                    0.5,
                    (
                        self.__PLAYER_SCORE_ROW_HEIGHT
                        + self.__PLAYER_SCORE_ROW_HEIGHT * rank
                    ),
                ),
                rank=rank,
                parent=self.__parent,
            )
        return players_score_rows

    def mount(self) -> None:
        for player_score_row_ui in self.__players_scores_ui.values():
            player_score_row_ui.mount()

    def unmount(self) -> None:
        for player_score_row_ui in self.__players_scores_ui.values():
            player_score_row_ui.unmount()

    def delete(self) -> None:
        for player_score in self.__players_scores_ui.values():
            player_score.delete()


class LeaderBoardTable:
    def __init__(
        self,
        engine: Engine,
        parent: BaseImage,
        game_state_manager: GameStateManager,
    ) -> None:
        self.__game_state_manager: GameStateManager = game_state_manager
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__leaderboard_container: GridImage = (
            self.__new_leaderboard_container()
        )
        self.__leaderboard_panel: PngImage = self.__new_leader_panel()
        self.__wood_background: PngImage = self.__new_wood_background()
        self.__black_transparent_background: PixelImage = (
            self.__new_black_transparent_background()
        )
        self.__players_score_header_table: PlayersLeaderboardTableHeader = (
            PlayersLeaderboardTableHeader(
                engine=self.__engine,
                parent=self.__black_transparent_background,
            )
        )
        self.__players_score_rows: PlayersLeaderboardRows = (
            PlayersLeaderboardRows(
                engine=self.__engine,
                players_score=self.__game_state_manager.players_score,
                parent=self.__black_transparent_background,
            )
        )

    def mount(self) -> None:
        self.__leaderboard_panel.mount()
        self.__leaderboard_container.mount()
        self.__wood_background.mount()
        self.__black_transparent_background.mount()
        self.__players_score_header_table.mount()
        self.__players_score_rows.mount()

    def unmount(self) -> None:
        self.__leaderboard_panel.unmount()
        self.__leaderboard_container.unmount()
        self.__wood_background.unmount()
        self.__black_transparent_background.unmount()
        self.__players_score_header_table.unmount()
        self.__players_score_rows.unmount()

    def __new_leader_panel(self) -> PngImage:
        leaderboard_panel: PngImage = (
            self.__engine.new_image(
                width=0.4,
                height=0.1,
                image_type=ImageType.PNG_IMAGE,
                path="src/assests/backgrounds/banner.png",
                position=(0.5, -0.084),
            )
            .set_parent(self.__leaderboard_container)
            .center_x()
            .create()
        )
        leaderboard_panel.add_text(
            text=self.__engine.new_text(
                text="LEADERBOARD",
                font_size=int(leaderboard_panel.width * 0.06),
                lettere_spacing=4,
                color=RgbColors.WHITE,
            ).to_center(),
            position=(0.5, 0.5),
        )
        return leaderboard_panel

    def __new_wood_background(self) -> PngImage:
        return (
            self.__engine.new_image(
                image_type=ImageType.PNG_IMAGE,
                width=0.762,
                height=0.75,
                position=(0.494, 0.5),
                path="src/assests/backgrounds/wood_background.png",
            )
            .set_parent(self.__leaderboard_container)
            .to_center()
            .create()
        )

    def __new_black_transparent_background(self) -> PixelImage:
        background: PixelImage = (
            self.__engine.new_image(
                width=1.0,
                height=1.0,
                image_type=ImageType.PIXEL_IMAGE,
                position=(0.0, 0.0),
            )
            .set_parent(self.__wood_background)
            .create()
        )
        background.set_background_color(RgbColors.BLACK_TRANS)
        return background

    def __new_leaderboard_container(self) -> GridImage:
        return (
            self.__engine.new_image(
                width=0.35,
                height=0.64,
                image_type=ImageType.GRID_IMAGE,
                total_rows=4,
                total_cols=5,
                col=2,
                row=3,
                path="src/assests/menu/green_menu.png",
                position=(0.5, 0.25),
            )
            .set_parent(self.__parent)
            .center_x()
            .create()
        )

    def delete(self) -> None:
        self.__leaderboard_container.delete_childrens()
        # self.__leaderboard_panel.delete()
        # self.__wood_background.delete()
        # self.__black_transparent_background.delete()
        # self.__players_score_header_table.delete()
        # self.__players_score_rows.delete()
