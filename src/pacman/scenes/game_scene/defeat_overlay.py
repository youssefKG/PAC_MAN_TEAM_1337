import time
from src.core import Engine, ImageType, PixelImage, RgbColors, Text


class DefeatOverlay:
    _TEXT_SCALES: tuple[float, ...] = (.05, .15, .3, .45, .6, .75, .9)
    _TEXT_COLORS: tuple[RgbColors, ...] = (
        RgbColors.WHITE, RgbColors.GREEN, RgbColors.YELLOW
    )

    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine = engine
        self.__parent = parent
        self.__background = self.__new_background()
        self.__background.set_background_color(RgbColors.BLACK_TRANS)

        self.__scaled_texts: list[Text] = []
        self.__full_size_color_texts: list[Text] = []
        self.__visible_size_index: int = -1
        self.__display_message: str = "GAME OVER"
        self.__is_displayed: bool = False
        self.__is_updated_text: bool = False

        self.__last_update_time: float | None = None
        self.__scale_elapsed_time: float = 0.25
        self.__scale_step_delay: float = .2
        self.__blink_elapsed_time: float = 0.0
        self.__blink_interval: float = .35
        self.__blink_color_index: int = 0
        self.__is_full_size_text_visible: bool = True
        self.__is_blinking: bool = False
        self.__blink_only: bool = False

        self.update_text(self.__display_message)

    def hide(self) -> None:
        self.__background.hide()
        for text_image in self.__scaled_texts:
            text_image.hide()
        self.__is_displayed = False
        self.__last_update_time = None

    def display(self) -> None:
        self.__background.display()
        self.__is_displayed = True
        if self.__visible_size_index < 0 and self.__scaled_texts:
            self.__show_text_size(0)
        self.__last_update_time = time.perf_counter()

    def render(self) -> None:
        if not self.__is_displayed:
            return
        self.__background.render()
        if 0 <= self.__visible_size_index < len(self.__scaled_texts):
            self.__scaled_texts[self.__visible_size_index].mount()

    def update_text(self, text: str | None, *, blink_only: bool = False) -> None:
        self.__display_message = text or ""
        self.__blink_only = blink_only
        self.__reset_animation()
        self.__clear_scaled_texts()
        if self.__display_message:
            if blink_only:
                font_size = max(
                    1,
                    int(self.__background.width * .9 / (len(self.__display_message) * 1.04))
                )
                self.__scaled_texts.append(
                    self.__create_centered_text(font_size, RgbColors.WHITE)
                )
                self.__visible_size_index = 0
                self.__is_blinking = True
                if self.__is_displayed:
                    self.__scaled_texts[0].display()
            else:
                self.__create_scaled_texts()

    def update(self) -> None:
        if not self.__is_displayed or not self.__scaled_texts:
            return

        delta_time = self.__get_delta_time()
        if self.__blink_only:
            self.__blink_elapsed_time += delta_time
            while self.__blink_elapsed_time >= self.__blink_interval:
                self.__blink_elapsed_time -= self.__blink_interval
                self.__is_full_size_text_visible = not self.__is_full_size_text_visible
                if self.__is_full_size_text_visible:
                    self.__scaled_texts[0].display()
                else:
                    self.__scaled_texts[0].hide()
        elif self.__is_at_full_size:
            self.__update_full_size_blink(delta_time)
        else:
            self.__update_scale_steps(delta_time)

    def __get_delta_time(self) -> float:
        current_time = time.perf_counter()
        if self.__last_update_time is None:
            self.__last_update_time = current_time
            return 0.0

        delta_time = current_time - self.__last_update_time
        self.__last_update_time = current_time
        return delta_time

    def __update_scale_steps(self, delta_time: float) -> None:
        self.__scale_elapsed_time += delta_time
        while self.__scale_elapsed_time >= self.__scale_step_delay:
            self.__scale_elapsed_time -= self.__scale_step_delay
            self.__show_text_size(self.__visible_size_index + 1)
            if self.__is_at_full_size:
                self.__blink_elapsed_time = 0.0
                return

    def __update_full_size_blink(self, delta_time: float) -> None:
        self.__blink_elapsed_time += delta_time
        while self.__blink_elapsed_time >= self.__blink_interval:
            self.__blink_elapsed_time -= self.__blink_interval
            self.__is_full_size_text_visible = not self.__is_full_size_text_visible
            self.__blink_color_index = (
                self.__blink_color_index + 1
            ) % len(self._TEXT_COLORS)
            self.__scaled_texts[-1].hide()
            for text_image in self.__full_size_color_texts:
                text_image.hide()
            full_size_text = self.__full_size_color_texts[self.__blink_color_index]
            if self.__is_full_size_text_visible:
                full_size_text.display()

    def __show_text_size(self, index: int) -> None:
        if self.__visible_size_index >= 0:
            self.__scaled_texts[self.__visible_size_index].hide()
        self.__visible_size_index = min(index, len(self.__scaled_texts) - 1)
        self.__scaled_texts[self.__visible_size_index].display()
        self.__is_full_size_text_visible = True
        if self.__is_at_full_size:
            self.__is_blinking = True

    @property
    def __is_at_full_size(self) -> bool:
        return self.__visible_size_index == len(self.__scaled_texts) - 1

    def __reset_animation(self) -> None:
        self.__visible_size_index = -1
        self.__scale_elapsed_time = 0.0
        self.__blink_elapsed_time = 0.0
        self.__is_full_size_text_visible = True
        self.__is_blinking = False
        self.__blink_color_index = 0

    def __clear_scaled_texts(self) -> None:
        self.__background.update_text(
            text=self.__engine.new_text(
                font_size=1,
                lettere_spacing=0,
                color=RgbColors.WHITE,
                text=""
            ),
            position=(0.0, 0.0)
        )
        self.__scaled_texts.clear()
        for text_image in self.__full_size_color_texts:
            text_image.delete()
        self.__full_size_color_texts.clear()

    def __create_scaled_texts(self) -> None:
        largest_font_size = max(
            1,
            int(self.__background.width / (len(self.__display_message) * 1.04))
        )
        for index, scale in enumerate(self._TEXT_SCALES):
            font_size = max(1, int(largest_font_size * scale))
            color = self._TEXT_COLORS[index % len(self._TEXT_COLORS)]
            self.__scaled_texts.append(self.__create_centered_text(font_size, color))
        full_size_font = max(1, int(largest_font_size * self._TEXT_SCALES[-1]))
        self.__full_size_color_texts = [
            self.__create_centered_text(full_size_font, color)
            for color in self._TEXT_COLORS
        ]
        for text_image in self.__full_size_color_texts:
            text_image.set_position(self.__scaled_texts[-1].position)
            text_image.mount()
            text_image.hide()

    def __create_centered_text(self, font_size: int, color: RgbColors) -> Text:
        letter_spacing = max(1, int(font_size * .04))
        text_width = len(self.__display_message) * (font_size + letter_spacing)
        text_image = self.__engine.new_text(
            font_size=font_size,
            lettere_spacing=letter_spacing,
            color=color,
            text=self.__display_message
        )
        self.__background.add_text(
            text_image,
            position=(
                (self.__background.width - text_width) / (2 * self.__background.width),
                (self.__background.height - font_size) / (2 * self.__background.height)
            )
        )
        text_image.mount()
        text_image.hide()
        return text_image

    def __new_background(self) -> PixelImage:
        return self.__engine.new_image(
            width=1.,
            height=1.,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.5, .5),
            is_visible=False
        ).set_parent(self.__parent).to_center().create()

    @property
    def is_updated_text(self) -> bool:
        return self.__is_updated_text

    @is_updated_text.setter
    def is_updated_text(self, is_updated: bool) -> None:
        self.__is_updated_text = is_updated

    @property
    def is_blinking(self) -> bool:
        return self.__is_blinking
