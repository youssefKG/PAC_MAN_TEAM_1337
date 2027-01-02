"""Core building blocks of the game engine.

This package re-exports the most used names so they can be imported
directly from it:

- ``Engine`` and ``engine``: the engine class and its shared instance.
- ``BaseImage``, ``PixelImage``, ``GridImage``, ``FrameImage``,
  ``PngImage``, ``Container`` and ``ImageType``: image types.
- ``Text``: text drawn with the bitmap font.
- ``EventContainer`` and ``Key``: keyboard event handling.
- ``RgbColors``: predefined colors.
- ``Vector2``: two-dimensional vector.
"""

from .engine import Engine, engine
from .image import (
    FrameImage,
    ImageType,
    PixelImage,
    GridImage,
    PngImage,
    BaseImage,
    Container,
)
from .rgb_colors import RgbColors
from .vector2 import Vector2
from src.core.text import Text
from .event import EventContainer, Key

__all__ = [
    "Engine",
    "engine",
    "RgbColors",
    "Vector2",
    "FrameImage",
    "ImageType",
    "PixelImage",
    "BaseImage",
    "GridImage",
    "PngImage",
    "Text",
    "EventContainer",
    "Key",
    "Container",
]
