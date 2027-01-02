"""Two-dimensional vector used for positions and offsets."""

import math
from typing import override


class Vector2:
    """Mutable 2D vector with ``x`` and ``y`` components."""

    __slots__: tuple[str, str] = ("__x", "__y")

    def __init__(self, /, *, x: float, y: float) -> None:
        """Create a vector.

        Args:
            x: Horizontal component.
            y: Vertical component.
        """
        self.__x: float = x
        self.__y: float = y

    def translate_x(self, x: float) -> None:
        """Add an offset to the horizontal component.

        Args:
            x: Offset to add.
        """
        self.__x += x

    def translate_y(self, y: float) -> None:
        """Add an offset to the vertical component.

        Args:
            y: Offset to add.
        """
        self.__y += y

    def move_to(self, position: "Vector2") -> None:
        """Copy the components of another vector.

        Args:
            position: Vector to copy.
        """
        self.__x = position.x
        self.__y = position.y

    def add(
        self,
        other: "Vector2 | None" = None,
        x: int | float = 0.0,
        y: int | float = 0.0,
    ) -> None:
        """Add a vector or separate offsets to this vector, in place.

        Args:
            other: Vector to add. If given, ``x`` and ``y`` are ignored.
            x: Horizontal offset.
            y: Vertical offset.
        """
        if other is not None:
            self.__x += other.x
            self.__y += other.y
        else:
            self.__x += x
            self.__y += y

    @property
    def x(self) -> float:
        """Horizontal component."""
        return self.__x

    @x.setter
    def x(self, x_value: float) -> None:
        self.__x = x_value

    @property
    def y(self) -> float:
        """Vertical component."""
        return self.__y

    @y.setter
    def y(self, y_value: float) -> None:
        self.__y = y_value

    @override
    def __eq__(self, vector: object) -> bool:
        """Check whether two vectors have equal components.

        Args:
            vector: Object to compare with.

        Returns:
            True if ``vector`` is a ``Vector2`` with the same components.
        """
        return (
            isinstance(vector, Vector2)
            and vector.x == self.__x
            and vector.y == self.__y
        )

    def magnitude(self, vector: "Vector2 | None" = None) -> float:
        """Compute this vector's length or its distance to another.

        Args:
            vector: Optional point to measure the distance to.

        Returns:
            The length, or the distance if ``vector`` is given.
        """
        if vector is None:
            return math.sqrt(self.__x**2 + self.__y**2)
        return math.sqrt(
            (vector.x - self.__x) ** 2 + (vector.y - self.__y) ** 2
        )

    def normalize(self) -> "Vector2":
        """Return a vector of length 1 with the same direction.

        Returns:
            A new normalized vector.

        Raises:
            ZeroDivisionError: If the vector has length zero.
        """
        magnitude: float = self.magnitude()
        return Vector2(x=self.__x / magnitude, y=self.__y / magnitude)

    def sub(self, vector: "Vector2") -> "Vector2":
        """Return the vector pointing from this one to another.

        Args:
            vector: Target vector.

        Returns:
            A new vector equal to ``vector - self``.
        """
        return Vector2(x=vector.x - self.__x, y=vector.y - self.__y)

    @override
    def __str__(self) -> str:
        """Return the components as readable text."""
        return f"x={self.__x}, y={self.__y}"

    def __add__(self, vector: "Vector2") -> "Vector2":
        """Return the sum of two vectors.

        Args:
            vector: Vector to add.

        Returns:
            A new vector.
        """
        return Vector2(x=vector.x + self.__x, y=vector.y + self.__y)


__all__ = ["Vector2"]
