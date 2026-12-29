import time

from src.core import BaseImage, Engine, ImageType, PixelImage, RgbColors, Text
from src.core.vector2 import Vector2


TEXT_SCALES = (.05, .15, .3, .45, .6, .75, .9)
TEXT_COLORS = (RgbColors.WHITE, RgbColors.GREEN, RgbColors.YELLOW)


class AnimationTimer:

    def __init__(self, /, *, engine: Engine, parent: BaseImage) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__background: PixelImage = self.__new_background()
        self.__frames = [
            self.__new_digit(digit, step)
            for digit in "123"
            for step in range(len(TEXT_SCALES))
        ]
        self.__started_at: float | None = None
        self.__frame_index: int | None = None
        self.__visible_frame: int | None = None

    def __new_background(self) -> PixelImage:
        background = self.__engine.new_image(
            width=1.,
            height=1.,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.5, .5),
        ).set_parent(self.__parent).to_center().create()
        background.set_background_color(RgbColors.BLACK_TRANS)
        return background

    def __new_digit(self, digit: str, step: int) -> Text:
        width, height = self.__parent.width, self.__parent.height
        size = max(1, int(min(width * .07, height * .105) * TEXT_SCALES[step] * 4 / 6))
        text = self.__engine.new_text(
            text=digit,
            font_size=size,
            lettere_spacing=0,
            color=TEXT_COLORS[step % len(TEXT_COLORS)]
        )
        text.set_position(
            Vector2(
                x=self.__parent.position.x + (width - size) / 2,
                y=self.__parent.position.y + (height - size) / 2,
            )
        )
        text.unmount()
        return text

    def mount(self) -> None:
        if self.__started_at is None:
            self.__background.mount()
            self.__started_at = time.perf_counter()
            self.__frame_index = 0

    def unmount(self) -> None:
        if self.__started_at is not None:
            self.__background.unmount()
        self.__started_at = None
        self.__frame_index = None
        if self.__visible_frame is not None:
            self.__frames[self.__visible_frame].unmount()
            self.__visible_frame = None

    def update(self) -> None:
        if self.__started_at is None:
            return

        elapsed = time.perf_counter() - self.__started_at
        frame_index = int(elapsed * len(TEXT_SCALES))
        self.__frame_index = frame_index if frame_index < len(self.__frames) else None

    def render(self) -> None:
        if self.__frame_index == self.__visible_frame:
            if self.__frame_index:
                self.__frames[self.__frame_index].mount()
            return

        if self.__visible_frame is not None:
            self.__frames[self.__visible_frame].unmount()

        self.__visible_frame = self.__frame_index

        if self.__visible_frame is not None:
            self.__frames[self.__visible_frame].mount()

