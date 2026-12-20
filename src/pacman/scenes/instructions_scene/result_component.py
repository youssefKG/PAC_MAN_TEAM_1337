from src.core import Engine, BaseImage, RgbColors, PixelImage, ImageType, FrameImage, EventContainer, GridImage
from enum import Enum, auto

FIRE_WORK_FRAME_NUM = 29


class ButtonResultType(Enum):
    RESTART = auto()
    BACK = auto()
    


class ResultButton:
    def __init__(
        self,
        *,
        engine: Engine,
        parent: BaseImage,
        position: tuple[int | float, int | float],
        title: str,
        width: float= 0.4,
        height: float=0.4
    ) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__position: tuple[int | float, int | float] = position
        self.__title: str = title
        self.__width: float = width
        self.__height: float = height
        self.__background: PixelImage = self.__new_background()
        self.__container: GridImage = self.__new_container()

    def __new_container(self) -> GridImage:
        return self.__engine.new_image(
            image_type=ImageType.GRID_IMAGE,
            width=.4,
            height=.2,
            path="src/assests/grid/green_menu.png",
            total_rows=4,
            total_cols=4,
            row=3,
            col=2,
            position=(.5, .5)
        ).set_parent(self.__parent).create()

    def __new_background(self) -> PixelImage:
        background: PixelImage = self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                height=self.__height,
                width=self.__width,
                position=(0., 0.),
                is_visible=False
        ).set_parent(self.__parent).create()
        background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        background.add_text(
            text=self.__engine.new_text(
                text=self.__title,
                font_size=int(background.width * 0.1),
                lettere_spacing=0,
                color=RgbColors.WHITE
            ).to_center(),
            position=(.5, .5)
        )
        return background


class VictoryComponent:
    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__container: PixelImage = self.__new_container()
        self.__background: PixelImage = self.__new_background()
        self.__fire_work: FrameImage = self.__new_fire_work()
        self.__fire_work_frame_counter: int = 0
        self.__is_fire_work_finished: bool = False
        self.__restart_button = ResultButton(
            engine=self.__engine,
            parent=self.__background,
            title="Restart",
            width=.4,
            height=.2,
            position=(.0, .0)
        )

    def __new_container(self) -> PixelImage:
        background: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=1.,
            height=1.,
            position=(.0, .0)
        ).set_parent(self.__parent).create()
        return background

    def __new_background(self) -> PixelImage:
        background: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=1.,
            height=1.,
            position=(.0, .0)
        ).set_parent(self.__parent).create()
        background.set_background_color(RgbColors.BLACK_TRANS)
        return background

    def __new_fire_work(self) -> FrameImage:
        return self.__engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=1.,
            height=1.,
            position=(.0, .0),
            frames=29,
            time_per_frame=.1,
            path="src/assests/frames/fire_work.png",
        ).set_parent(self.__background).create()
    
    def render(self) -> None:
        if self.__fire_work_frame_counter < FIRE_WORK_FRAME_NUM:
            self.__fire_work.render()
            self.__fire_work_frame_counter += 1
        elif self.__fire_work_frame_counter == FIRE_WORK_FRAME_NUM and not self.__is_fire_work_finished:
            self.__fire_work.hide()
            self.__is_fire_work_finished = True

    def reset(self) -> None:
        self.__fire_work_frame_counter = 0
        self.__is_fire_work_finished = False
