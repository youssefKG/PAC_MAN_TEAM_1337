from src.core import PixelImage, Engine, ImageType, PngImage, RgbColors


class Timer:

    def __init__(self, /, *, engine: Engine, parent: PixelImage) -> None:
        self.__engine: Engine = engine 
        self.__window_width, self.__window_height = self.__engine.window_dimension
        self.__parent = parent

        self.__counter_wrapper: PngImage = self.__new_counter_wrapper()
        self.__time_background: PixelImage = self.__new_time_background()
        self.__add_counter_number()

        self.__start_time: float = .0
        self.__last_time: str = "0000"

    def __new_time_background(self) -> PixelImage:
        time_background: PixelImage = self.__engine.new_image(
            width=.2,
            height=.15,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.55, .5)
        ).set_parent(self.__counter_wrapper).to_center().create()
        time_background.set_background_color(RgbColors.BLACK)
        return time_background 

    def __add_counter_number(self) -> None:
        self.__time_background.add_text(
            text=self.__engine.new_text(
                font_size=15,
                lettere_spacing=4,
                color=RgbColors.WHITE,
                text="0000"
            ),
            position=(.2, .35)
        )

    def __new_counter_wrapper(self) -> PngImage:
        return self.__engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=.3,
            height=.27,
            path="src/assests/counter_wrapper.png",
            position=(.345, .85),
        ).set_parent(self.__parent).center_y().create()

    def __update_timer(self) -> None:
        time_as_string: str = str(int(self.__start_time))
        while len(time_as_string) < 4:
            time_as_string = "0" + time_as_string
        time_as_string = " ".join([time_as_string[:2], time_as_string[2:]])
        if self.__last_time == time_as_string:
            return

        self.__time_background.update_text(
            text=self.__engine.new_text(
                font_size=15,
                lettere_spacing=3,
                color=RgbColors.WHITE,
                text=time_as_string
            ),
            position=(.12, .35)
        ) 
        self.__last_time = time_as_string

    def update(self, elapsed_time: float) -> None:
        self.__start_time += elapsed_time
        self.__update_timer()
        self.__counter_wrapper.update(elapsed_time)

