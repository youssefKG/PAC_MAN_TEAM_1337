
from enum import Enum


class Direction(Enum):
    UP = 0
    DOWN = 2
    LEFT = 3
    RIGHT = 1


class Wall(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


__all__ = ["Direction", "Wall"]

