from src.core import Engine, BaseImage, ImageType, PixelImage, RgbColors, FrameImage

class Timer:
    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__timer_background: PixelImage
        self.__sandclock: FrameImage

    def __new_timer_background(self) -> PixelImage:
        timer_background: PixelImage =  self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=1.,
                height=1.,
                position=(0, 0),
        ).set_parent(self.__parent).create()
        timer_background.set_background_color(RgbColors.BLACK_TRANS)
        return timer_background

    def __new_sandclock(self) -> FrameImage:
        return self.__engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=.2,
            height=.3,
            position=(.5, .5),
            time_per_frame=.1,
            frames=5,
            path="src/assests/frames/sandclock.png",
        ).set_parent(self.__timer_background).to_center().create()


    def mount(self) -> None:
        self.__timer_background = self.__new_timer_background()
        self.__sandclock = self.__new_sandclock()
        self.__timer_background.mount()
        self.__sandclock.mount()

    def unmount(self) -> None:
        self.__timer_background.unmount()
        self.__sandclock.unmount()
        self.__timer_background.delete()
        self.__sandclock.delete()

    def render(self) -> None:
        self.__sandclock.render()
