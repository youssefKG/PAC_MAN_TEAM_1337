"""Load and validate the bitmap font used to draw text."""

import os
from typing import Annotated, Literal
from pydantic import Field, RootModel, StringConstraints, ValidationError


class BitMapLoaderError(Exception):
    """Raised when the character bitmap file cannot be loaded."""

    ...


SIZE = 40
Char = Annotated[str, StringConstraints(min_length=1, max_length=1)]
Pixel = Literal[0, 1]
Row = Annotated[list[Pixel], Field(min_length=SIZE, max_length=SIZE)]
Glyph = Annotated[list[Row], Field(min_length=SIZE, max_length=SIZE)]


class CharacterBitmapModel(RootModel[dict[Char, Glyph]]):
    """Validation model mapping each character to its glyph.

    A glyph is a ``SIZE`` by ``SIZE`` grid of pixels, each 0 or 1.
    """

    def __getitem__(self, char: str) -> Glyph:
        """Return the glyph of a character.

        Args:
            char: Character to look up.

        Returns:
            The character's glyph.

        Raises:
            KeyError: If the character has no glyph.
        """
        return self.root[char]


class BitMapLoader:
    """Load the character glyphs from the bitmap JSON file."""

    __BIT_MAP_PATH: str = "src/core/text/characteres_bit_map.json"

    def __init__(self) -> None:
        """Load the glyphs.

        Raises:
            BitMapLoaderError: If the file cannot be read or is invalid.
        """
        self.__characteres_bit_map: dict[Char, Glyph] = (
            self.__load_characteres_bit_map()
        )

    def __load_characteres_bit_map(self) -> dict[Char, Glyph]:
        """Read and validate the bitmap file.

        Returns:
            The glyphs indexed by character.

        Raises:
            BitMapLoaderError: If the file cannot be read or is invalid.
        """
        path: str = os.path.abspath(self.__BIT_MAP_PATH)
        try:
            with open(path, "r", encoding="utf-8") as file:
                content: str = file.read()
        except FileNotFoundError as error:
            raise BitMapLoaderError(
                f"Font file not found: {path}. "
                + "Run the game from the project root."
            ) from error
        except PermissionError as error:
            raise BitMapLoaderError(
                f"No permission to read font file: {path}. "
                + "Check the file permissions."
            ) from error
        except (OSError, UnicodeDecodeError) as error:
            raise BitMapLoaderError(
                f"Could not read font file {path}: {error}"
            ) from error
        try:
            return CharacterBitmapModel.model_validate_json(content).root
        except ValidationError as error:
            first = error.errors()[0]
            location = " -> ".join(str(part) for part in first["loc"])
            raise BitMapLoaderError(
                f"Invalid font file {path} at "
                + f"{location or 'top level'}: {first['msg']} "
                + f"({error.error_count()} error(s) in total)."
            ) from error

    @property
    def characteres(self) -> dict[Char, Glyph]:
        """All loaded glyphs, indexed by character."""
        return self.__characteres_bit_map

    def __getitem__(self, char: str) -> Glyph:
        """Return the glyph of a character.

        Args:
            char: Character to look up.

        Returns:
            The character's glyph.

        Raises:
            KeyError: If the character has no glyph.
        """
        return self.__characteres_bit_map[char]
