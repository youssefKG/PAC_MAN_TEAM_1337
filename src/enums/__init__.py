"""Enumerations for movement directions and wall sides."""

from enum import Enum


class Direction(Enum):
    """Direction of movement, numbered clockwise from up."""

    UP = 0
    RIGHT = 1
    DOWN = 2
    LEFT = 3


class Wall(Enum):
    """Side of a maze cell, numbered clockwise from north.

    Each value matches the ``Direction`` that faces that side.
    """

    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3


__all__ = ["Direction", "Wall"]
