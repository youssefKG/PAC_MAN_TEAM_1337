import time
from src.core import Engine, ImageType, PixelImage, RgbColors, Text


class InputOverlay:
    def __init__(self, engine: Engine, parent: PixelImage) -> None:
        self.__engine = engine
        self.__parent = parent

        self.__background = self.__create_background()
        self.__background.set_background_color(RgbColors.BLACK_TRANS)

        self.__name_input_box = self.__create_name_input_box()
        self.__texts: list[Text] = []
        self.__message: str = ""
        self.__player_name: str = ""
        self.__is_displayed = False
        self.__new_score_text: Text | None = None
        self.__is_new_score_visible: bool = True
        self.__blink_elapsed: float = 0.0
        self.__last_update_time: float | None = None
        self.__blink_delay: float = .7
        self.__redraw_texts()

    def display(self) -> None:
        self.__background.display()
        self.__name_input_box.display()
        self.__is_displayed = True
        self.__last_update_time = time.perf_counter()
        for text in self.__texts:
            text.display()

    def hide(self) -> None:
        self.__background.hide()
        self.__name_input_box.hide()
        self.__is_displayed = False
        self.__last_update_time = None
        for text in self.__texts:
            text.hide()

    def render(self) -> None:
        if not self.__is_displayed:
            return
        self.__background.render()
        self.__name_input_box.render()
        for text in self.__texts:
            text.mount()

    def update_message(self, message: str) -> None:
        self.__message = message
        self.__is_new_score_visible = True
        self.__blink_elapsed = 0.0
        self.__redraw_texts()

    def update(self) -> None:
        if not self.__is_displayed or self.__new_score_text is None:
            return
        current_time = time.perf_counter()
        if self.__last_update_time is None:
            self.__last_update_time = current_time
            return
        self.__blink_elapsed += current_time - self.__last_update_time
        self.__last_update_time = current_time
        while self.__blink_elapsed >= self.__blink_delay:
            self.__blink_elapsed -= self.__blink_delay
            self.__is_new_score_visible = not self.__is_new_score_visible
            if self.__is_new_score_visible:
                self.__new_score_text.display()
            else:
                self.__new_score_text.hide()

    def add_name_character(self, character: str) -> None:
        if len(self.__player_name) >= 10:
            return
        if character != " " and not character.isalpha():
            return
        self.__player_name += character.upper()
        self.__redraw_texts()

    def remove_last_name_character(self) -> None:
        if not self.__player_name:
            return
        self.__player_name = self.__player_name[:-1]
        self.__redraw_texts()

    @property
    def player_name(self) -> str:
        return self.__player_name

    def __redraw_texts(self) -> None:
        self.__background.update_text(
            text=self.__engine.new_text(
                font_size=1,
                lettere_spacing=0,
                color=RgbColors.WHITE,
                text=""
            ),
            position=(0.0, 0.0)
        )
        self.__texts.clear()
        self.__new_score_text = None
        if self.__message:
            size_ratio = .9 / max(1, len(self.__message))
            self.__new_score_text = self.__add_centered_text(
                self.__message, .05, size_ratio, RgbColors.WHITE
            )
            if not self.__is_new_score_visible:
                self.__new_score_text.hide()
        self.__add_centered_text("ENTER YOUR NAME", .32, .05)
        if self.__player_name:
            name_size = .05
            self.__add_centered_text(self.__player_name, .535, name_size, RgbColors.BLACK)

    def __add_centered_text(
        self,
        message: str,
        y: float,
        size_ratio: float,
        color: RgbColors = RgbColors.WHITE
    ) -> Text:
        font_size = int(self.__background.width * size_ratio)
        text_width = len(message) * font_size
        text = self.__engine.new_text(
            font_size=font_size,
            lettere_spacing=0,
            color=color,
            text=message
        )
        self.__background.add_text(
            text,
            position=(
                (self.__background.width - text_width) / (2 * self.__background.width),
                y
            )
        )
        text.mount()
        if self.__is_displayed:
            text.display()
        else:
            text.hide()
        self.__texts.append(text)
        return text

    def __create_background(self) -> PixelImage:
        return self.__engine.new_image(
            width=1.,
            height=1.,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.5, .5),
            is_visible=False
        ).set_parent(self.__parent).to_center().create()

    def __create_name_input_box(self) -> PixelImage:
        name_input_box = self.__engine.new_image(
            width=.6,
            height=.12,
            image_type=ImageType.PIXEL_IMAGE,
            position=(.5, .56),
            is_visible=False
        ).set_parent(self.__background).to_center().create()
        name_input_box.set_background_color(RgbColors.WHITE)
        return name_input_box
