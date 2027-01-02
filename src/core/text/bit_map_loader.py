import os
from typing import Annotated, Literal
from pydantic import Field, RootModel, StringConstraints, ValidationError


class BitMapLoaderError(Exception): ...


SIZE = 40
Char = Annotated[str, StringConstraints(min_length=1, max_length=1)]
Pixel = Literal[0, 1]
Row = Annotated[list[Pixel], Field(min_length=SIZE, max_length=SIZE)]
Glyph = Annotated[list[Row], Field(min_length=SIZE, max_length=SIZE)]


class CharacterBitmapModel(RootModel[dict[Char, Glyph]]):
    def __getitem__(self, char: str) -> Glyph:
        return self.root[char]


class BitMapLoader:
    __BIT_MAP_PATH: str = "src/core/text/characteres_bit_map.json"

    def __init__(self) -> None:
        self.__characteres_bit_map: dict[Char, Glyph] = (
            self.__load_characteres_bit_map()
        )

    def __load_characteres_bit_map(self) -> dict[Char, Glyph]:
        if not os.access(self.__BIT_MAP_PATH, os.R_OK):
            raise BitMapLoaderError(
                "Permission Error: could not read " + f"{self.__BIT_MAP_PATH}",
            )
        elif not os.access(self.__BIT_MAP_PATH, os.F_OK):
            raise BitMapLoaderError(
                f"File does not exist: {self.__BIT_MAP_PATH}"
            )
        try:
            with open(self.__BIT_MAP_PATH, "r") as file:
                content: str = file.read()
                characteres_bit_map: dict[Char, Glyph] = (
                    CharacterBitmapModel.model_validate_json(content).root
                )
                return characteres_bit_map
        except ValidationError:
            raise BitMapLoaderError(f"Validation error: {self.__BIT_MAP_PATH}")
        except Exception as error:
            raise BitMapLoaderError(f"Error occur: f{str(error)}")

    @property
    def characteres(self) -> dict[Char, Glyph]:
        return self.__characteres_bit_map

    def __getitem__(self, char: str) -> Glyph:
        return self.__characteres_bit_map[char]
