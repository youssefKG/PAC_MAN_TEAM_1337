"""Text drawn on screen with a bitmap font."""

import sys
from typing_extensions import Self, Annotated

from src.mlx.libmlx import (
    Image,
    RendererType,
    image_to_window,
    image_from_bit_map,
    display_image,
    delete_image,
    hide_image,
    close_window,
)
from src.core.rgb_colors import RgbColors
from src.core.vector2 import Vector2
from src.utils import Logger
from .bit_map_loader import Pixel, Char, Glyph


class Text:
    """A string rendered as one image per character."""

    def __init__(
        self,
        /,
        *,
        renderer: RendererType,
        characteres: dict[Char, Glyph],
        text: str,
        font_size: int | float,
        lettere_spacing: int,
        color: RgbColors,
        line_spacing: int = 4,
        is_visible: bool = True,
    ) -> None:
        """Create the character images of a text.

        Args:
            renderer: MLX renderer that draws the text.
            characteres: Glyphs indexed by character.
            text: String to display. Newlines start a new line.
            font_size: Width and height of each character, in pixels.
            lettere_spacing: Space between characters, in pixels.
            color: Text color.
            line_spacing: Space between lines, in pixels.
            is_visible: Whether the text is visible when first mounted.

        Raises:
            SystemExit: If a character has no glyph.
        """
        self.__text: str = text
        self.__font_size: int | float = font_size
        self.__lettere_spacing: int = lettere_spacing
        self.__characteres: dict[Char, Glyph] = characteres
        self.__characteres_images: list[
            tuple[Image | None, Annotated[str, "character"]]
        ] = list()
        self.__line_spacing: int = line_spacing
        self.__renderer: RendererType = renderer
        self.__position: Vector2 = Vector2(x=0.0, y=0.0)
        self.__color: RgbColors = color
        self.__set_characteres_images()
        self.__has_been_on_window = False
        self.__is_visible: bool = is_visible

    def set_position(self, position: Vector2) -> None:
        """Set the top-left position of the text.

        Characters already placed in the window are not moved.

        Args:
            position: New position.
        """
        self.__position = position

    @property
    def position(self) -> Vector2:
        """Top-left position of the text."""
        return self.__position

    def __set_characteres_images(self) -> None:
        """Build an image for each character of the text.

        Raises:
            SystemExit: If a character has no glyph.
        """
        for ch in self.__text:
            if ch == "\n":
                self.__characteres_images.append((None, ch))
            elif ch not in self.__characteres:
                Logger.error(
                    f"Cannot find bit map for charatere {ch}", __name__
                )
                close_window(self.__renderer)
                sys.exit(1)
            else:
                ch_bit_map: list[list[Pixel]] = self.__characteres[ch]
                ch_image: Image = image_from_bit_map(
                    self.__renderer,
                    ch_bit_map,
                    int(self.__font_size),
                    int(self.__font_size),
                    self.__color.value,
                )
                self.__characteres_images.append((ch_image, ch))

    def mount(self) -> None:
        """Place the text in the window, or show it again.

        The first call positions the characters. Later calls only
        display them, if the text is visible.
        """
        offset: int = int(self.__position.x)
        y: int = int(self.__position.y)
        if not self.__has_been_on_window:
            for idx, (image, ch) in enumerate(self.__characteres_images):
                if image:
                    if not self.__is_visible:
                        hide_image(image)
                    image_to_window(self.__renderer, image, offset, int(y))
                    if idx != len(self.__characteres_images) - 1:
                        offset += self.__lettere_spacing
                    offset += int(self.__font_size)
                    self.__has_been_on_window = True
                elif ch == "\n":
                    y += int(self.__font_size) + self.__line_spacing
                    offset = int(self.__position.x)
        else:
            for image, _ in self.__characteres_images:
                if image and self.__is_visible:
                    display_image(image)

    def unmount(self) -> None:
        """Hide the text without changing its visibility setting."""
        for image, _ in self.__characteres_images:
            if image:
                hide_image(image)

    def display(self) -> None:
        """Mark the text as visible and show it."""
        self.__is_visible = True
        for _, (image, _) in enumerate(self.__characteres_images):
            if image:
                display_image(image)

    def hide(self) -> None:
        """Mark the text as hidden and hide it."""
        self.__is_visible = False
        for _, (image, _) in enumerate(self.__characteres_images):
            if image:
                hide_image(image)

    def center_x(self) -> Self:
        """Shift the position left by half the estimated text width.

        The estimate counts every character, so it is only accurate for
        single-line text.

        Returns:
            The text itself.
        """
        text_width = len(self.__text) * (
            self.__font_size + (self.__lettere_spacing)
        )
        self.__position.x -= text_width // 2
        return self

    def center_y(self) -> Self:
        """Shift the position up by half the font size.

        Returns:
            The text itself.
        """
        self.__position.y -= self.__font_size // 2
        return self

    def to_center(self) -> Self:
        """Center the text horizontally and vertically on its position.

        Returns:
            The text itself.
        """
        return self.center_x().center_y()

    def delete(self) -> None:
        """Hide and delete all character images."""
        for image, _ in self.__characteres_images:
            if image:
                hide_image(image)
                delete_image(self.__renderer, image)
