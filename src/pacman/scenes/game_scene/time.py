import time

from src.core import BaseImage, Engine, ImageType, PixelImage, RgbColors, Text


class AnimationTimer:
    _TEXT_SCALES = (.05, .15, .3, .45, .6, .75, .9)
    _TEXT_COLORS = (RgbColors.WHITE, RgbColors.GREEN, RgbColors.YELLOW)

    def __init__(self, /, *, engine: Engine, parent: BaseImage) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__background: PixelImage = self.__new_background()
        self.__frames = [
            self.__new_digit(digit, step)
            for digit in "123"
            for step in range(len(self._TEXT_SCALES))
        ]
        self.__started_at: float | None = None
        self.__visible_digit: Text | None = None

    def __new_background(self) -> PixelImage:
        background = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=1.,
            height=1.,
            position=(0, 0),
            is_visible=False,
        ).set_parent(self.__parent).create()
        background.set_background_color(RgbColors.BLACK_TRANS)
        return background

    def __new_digit(self, digit: str, step: int) -> Text:
        width, height = self.__background.width, self.__background.height
        size = max(1, int(min(width * .07, height * .105) * self._TEXT_SCALES[step] * 4 / 6))
        text = self.__engine.new_text(
            text=digit,
            font_size=size,
            lettere_spacing=0,
            color=self._TEXT_COLORS[step % len(self._TEXT_COLORS)]
        )
        self.__background.add_text(
            text, position=((width - size) / (2 * width), (height - size) / (2 * height))
        )
        text.hide()
        return text

    def mount(self) -> None:
        self.__background.display()
        self.__started_at = time.perf_counter()
        self.render()

    def unmount(self) -> None:
        self.__background.hide()
        self.__started_at = None
        if self.__visible_digit is not None:
            self.__visible_digit.hide()
            self.__visible_digit = None

    def render(self) -> None:
        if self.__started_at is None:
            return
        elapsed = time.perf_counter() - self.__started_at
        index = min(int(elapsed * len(self._TEXT_SCALES)), len(self.__frames) - 1)
        digit = self.__frames[index]
        if digit is self.__visible_digit:
            return
        if self.__visible_digit is not None:
            self.__visible_digit.hide()
        self.__visible_digit = digit
        digit.mount()
        digit.display()
