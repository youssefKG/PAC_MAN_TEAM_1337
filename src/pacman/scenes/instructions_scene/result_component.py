from src.core import Engine, BaseImage, RgbColors, PixelImage, ImageType, FrameImage, GridImage, PngImage
from enum import Enum, auto

FIRE_WORK_FRAME_NUM = 29


class ButtonResultType(Enum):
    RESTART = auto()
    BACK = auto()

class ResultStatus(Enum):
    VICTORY = auto()
    DEFEAT = auto()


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
        self.__container: GridImage = self.__new_container()
        self.__background: PixelImage = self.__new_background()

    def __new_container(self) -> GridImage:
        return self.__engine.new_image(
            image_type=ImageType.GRID_IMAGE,
            width=.4,
            height=.2,
            path="src/assests/grid/green_menu.png",
            total_rows=4,
            total_cols=5,
            row=3,
            col=2,
            position=self.__position,
        ).set_parent(self.__parent).create()

    def __new_background(self) -> PixelImage:
        background: PixelImage = self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                height=.75,
                width=.75,
                position=(.5, .5),
                # is_visible=False
        ).set_parent(self.__container).to_center().create()
        background.set_background_color(RgbColors.GREEN)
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

class Message:
    def __init__(self, engine: Engine, parent: BaseImage, message: str, color: RgbColors) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__color: RgbColors = color
        self.__message: str = message
        self.__container: PngImage = self.__new_container()


    def __new_container(self) -> PngImage:
        container: PngImage = self.__engine.new_image(
                image_type=ImageType.PNG_IMAGE,
                width=0.9,
                height=0.4,
                position=(.5, .3),
                path="src/assests/dialogue/dialogue.png",
        ).set_parent(self.__parent).to_center().create()
        container.add_text(
            text=self.__engine.new_text(
                text=self.__message,
                font_size=int(container.width * 0.06),
                lettere_spacing=0,
                color=RgbColors.WHITE,
            ).to_center(),
            position=(.5, .2)
        )
        container.add_text(
            text=self.__engine.new_text(
                text="Great work!\nYou're ready for the next\nchallenge",
                font_size=int(container.width * .04),
                lettere_spacing=0,
                color=RgbColors.WHITE,
            ),
            position=(.05, .5)
        )
        return container




class ResultComponent:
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
            width=.42,
            height=.2,
            position=(.1, .7)
        )
        self.__restart_button = ResultButton(
            engine=self.__engine,
            parent=self.__background,
            title="BACK TO MENU",
            width=.42,
            height=.2,
            position=(.5, .7)
        )
        self.__message: Message = Message(
                engine=self.__engine,
                parent=self.__parent,
                message="CONGRATULATIONS",
                color=RgbColors.RED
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
            time_per_frame=.03,
            path="src/assests/frames/fire_work.png",
        ).set_parent(self.__background).create()
    
    def render(self) -> None:
        # if self.__fire_work_frame_counter < FIRE_WORK_FRAME_NUM:
        self.__fire_work.render()
        # self.__fire_work_frame_counter += 1
        # elif self.__fire_work_frame_counter == FIRE_WORK_FRAME_NUM and not self.__is_fire_work_finished:
        #     self.__fire_work.hide()
            # self.__is_fire_work_finished = True

    def reset(self) -> None:
        self.__fire_work_frame_counter = 0
        self.__is_fire_work_finished = False
        pass

    def mount(self) -> None:
        pass


