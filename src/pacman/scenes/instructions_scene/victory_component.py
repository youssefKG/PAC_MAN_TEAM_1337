from src.core import Engine, BaseImage, RgbColors, PixelImage, ImageType, FrameImage, EventContainer

FIRE_WORK_FRAME_NUM = 29

class VictoryComponent:
    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__container: PixelImage = self.__new_container()
        self.__background: PixelImage = self.__new_background()
        self.__fire_work: FrameImage = self.__new_fire_work()
        self.__fire_work_frame_counter: int = 0
        self.__is_fire_work_finished: bool = False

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
