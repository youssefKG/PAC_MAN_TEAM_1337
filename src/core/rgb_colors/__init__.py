from enum import Enum


def create_color(r: int, g: int, b: int, t: int=0xFF000000) -> int:
    """Create a 32-bit ARGB color value from RGB components."""
    return t << 24 | (r << 16) | (g << 8) | b


class RgbColors(Enum):
    BLACK          = 0xFF000000
    WHITE          = 0xFFFFFFFF
    RED            = 192 << 24 | 32 << 16 | 32 << 8 | 128
    GREEN          = 130 << 24 | 10 << 16 | 255 << 8 | 0
    TRANSPARENT_GREEN = 45 << 24 | 0 << 16 | 255 << 8 | 0
    BLUE           = 0xFF0000FF

    YELLOW         = 0xFFFFFF00
    CYAN           = 0xFF00FFFF
    MAGENTA        = 0xFFFF00FF
    ORANGE = 192 << 24 | 0 << 16 | 165 << 8 | 255

    GRAY           = 0xFF808080
    DARK_GRAY      = 0xFF404040
    LIGHT_GRAY     = 0xFFC0C0C0

    PURPLE         = 0xFF800080
    PINK           = 0xFFFFC0CB
    BROWN          = 0xFFA52A2A

    NAVY           = 0xFF000080
    TEAL           = 0xFF008080
    LIME           = 0xFF00FF00
    OLIVE          = 0xFF808000
    MAROON         = 0xFF800000
    SILVER         = 0xFFC0C0C0
    BLACK_TRANS    = 180 << 24 | (0 << 16) | (0 << 8) | 0
    TRANSPARENT    = 0 << 24 | (0 << 16) | (0 << 8) | 0

__all__ = ["RgbColors"]
