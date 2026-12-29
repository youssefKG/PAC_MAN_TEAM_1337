import time

from src.core import BaseImage, Container, Engine, ImageType, PixelImage, RgbColors


TypeScalesText = tuple[float, float, float, float, float, float, float]


class DefeatMessage:
    _TEXT_SCALES: TypeScalesText = (.05, .15, .3, .45, .6, .75, .9)
    _TEXT_COLORS: tuple[RgbColors, ...] = (RgbColors.WHITE, RgbColors.GREEN, RgbColors.YELLOW)
    _SCALE_DELAY: float = .2
    _BLINK_INTERVAL: float = .35

    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        self.__engine = engine
        self.__parent = parent
        self.__message = "GAME OVER"
        self.__frames: list[Container] = []
        self.__active_frame: Container | None = None
        self.__started_at: float | None = None
        self.__prompt: Container | None = None
        self.__showing_prompt = False

    def mount(self) -> None:
        if self.__started_at is not None:
            return
        if not self.__frames:
            for index, scale in enumerate(self._TEXT_SCALES[:-1]):
                color = self._TEXT_COLORS[index % len(self._TEXT_COLORS)]
                self.__frames.append(self.__new_frame(scale, color))
            for color in self._TEXT_COLORS:
                self.__frames.append(self.__new_frame(self._TEXT_SCALES[-1], color))
        self.__show_frame(self.__frames[0])
        self.__showing_prompt = False
        self.__started_at = time.perf_counter()

    def unmount(self) -> None:
        if self.__started_at is None:
            return
        self.__show_frame(None)
        self.__started_at = None

    def show_continue_prompt(self) -> None:
        if self.__started_at is None:
            return
        if self.__prompt is None:
            self.__prompt = self.__new_frame(.9, RgbColors.WHITE, "PRESS ENTER TO CONTINUE")

        self.__showing_prompt = True
        self.__started_at = time.perf_counter()
        self.__show_frame(self.__prompt)

    def update(self) -> None:
        if self.__started_at is None:
            return
        elapsed = time.perf_counter() - self.__started_at
        if self.__showing_prompt:
            blink = int(elapsed / self._BLINK_INTERVAL)
            self.__show_frame(None if blink % 2 else self.__prompt)
            return
        full_size = len(self._TEXT_SCALES) - 1
        step = int(elapsed / self._SCALE_DELAY)
        if step < full_size:
            self.__show_frame(self.__frames[step])
            return

        blink_time = elapsed - full_size * self._SCALE_DELAY
        blink = int(blink_time / self._BLINK_INTERVAL)
        color = (blink // 2) % len(self._TEXT_COLORS)
        self.__show_frame(None if blink % 2 else self.__frames[full_size + color])

    @property
    def is_blinking(self) -> bool:
        if self.__started_at is None:
            return False
        return time.perf_counter() - self.__started_at >= (len(self._TEXT_SCALES) - 1) * self._SCALE_DELAY

    def __show_frame(self, frame: Container | None) -> None:
        if frame is self.__active_frame:
            return
        if self.__active_frame is not None:
            self.__active_frame.unmount()
        self.__active_frame = frame
        if frame is not None:
            frame.mount()

    def __new_frame(self, scale: float, color: RgbColors, message: str = "") -> Container:
        message = message or self.__message
        font_size = max(1, int(self.__parent.width * scale / (len(message) * 1.04)))
        frame = self.__engine.new_image(
            width=1.,
            height=1.,
            image_type=ImageType.CONTAINER,
            position=(0., 0.),
        ).set_parent(self.__parent).create()
        text = self.__engine.new_text(
            font_size=font_size,
            lettere_spacing=max(1, int(font_size * .04)),
            color=color,
            text=message,
        )
        frame.add_text(text.to_center(), position=(.5, .5))
        return frame


class DefeatOverlay:
    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        self.__engine = engine
        self.__parent = parent
        self.__container = self.__new_container()
        self.__background = self.__new_background()
        self.__message = DefeatMessage(engine, self.__background)

    def __new_container(self) -> Container:
        return self.__engine.new_image(
            image_type=ImageType.CONTAINER,
            width=1.,
            height=1.,
            position=(0., 0.),
        ).set_parent(self.__parent).create()

    def __new_background(self) -> PixelImage:
        background = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=1.,
            height=1.,
            position=(0., 0.),
        ).set_parent(self.__container).create()
        background.set_background_color(RgbColors.BLACK_TRANS)
        return background

    def mount(self) -> None:
        self.__container.mount()
        self.__background.mount()
        self.__message.mount()

    def unmount(self) -> None:
        self.__message.unmount()
        self.__background.unmount()
        self.__container.unmount()

    def update(self) -> None:
        self.__message.update()

    def show_continue_prompt(self) -> None:
        self.__message.show_continue_prompt()

    @property
    def is_blinking(self) -> bool:
        return self.__message.is_blinking
