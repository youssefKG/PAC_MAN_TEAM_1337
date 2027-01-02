"""Keyboard event handling on top of the MLX library."""

from enum import Enum
from src.mlx.libmlx import RendererType, key_hook, is_key_pressed
from typing import Callable, Annotated
from threading import Lock


class Key(Enum):
    """Keyboard keys, mapped to their MLX key codes."""

    SPACE = 32
    ENTER = 257
    BACKSPACE = 259
    DOWN = 264
    UP = 265
    RIGHT = 262
    ESC = 256
    LEFT = 263
    B = 66
    C = 67
    E = 69
    F = 70
    G = 71
    H = 72
    I = 73  # noqa: E741
    J = 74
    K = 75
    L = 76
    M = 77
    N = 78
    O = 79  # noqa: E741
    P = 80
    Q = 81
    R = 82
    W = 87
    D = 68
    A = 65
    S = 83
    T = 84
    U = 85
    V = 86
    X = 88
    Y = 89
    Z = 90


class EventContainer:
    """Group of key callbacks that can be switched on and off together.

    A container is off when created. It is truthy only while it is on.
    """

    def __init__(self) -> None:
        """Create an empty container that is switched off."""
        self.__is_on: bool = False
        self.__events_handlers: dict[
            Annotated[int, "event key"], Callable[[], None]
        ] = dict()

    def on(self) -> None:
        """Enable the container's callbacks."""
        self.__is_on = True

    def off(self) -> None:
        """Disable the container's callbacks."""
        self.__is_on = False

    def run(self, key: int) -> None:
        """Run the callback bound to a key, if the container is on.

        Args:
            key: Key code of the pressed key.
        """
        if self.__is_on:
            if key in self.__events_handlers:
                self.__events_handlers[key]()

    def add_event(self, *, key: Key, callback: Callable[[], None]) -> None:
        """Bind a callback to a key, replacing any previous binding.

        Args:
            key: Key that triggers the callback.
            callback: Function called without arguments.
        """
        self.__events_handlers[key.value] = callback

    def __bool__(self) -> bool:
        """Return True if the container is on."""
        return self.__is_on


class EventHandler:
    """Dispatch key presses to the registered event containers."""

    def __init__(self, renderer: RendererType, lock: Lock) -> None:
        """Create a handler with no containers.

        Args:
            renderer: MLX renderer that receives the key events.
            lock: Lock held while a container processes a key press.
        """
        self.__renderer: RendererType = renderer
        self.__events_containers: list[EventContainer] = list()
        self.__lock: Lock = lock

    def receive(self) -> None:
        """Register the key hook on the renderer."""
        key_hook(self.__renderer, self.__receive)

    def __receive(self, event_key: int) -> None:
        """Forward a pressed key to every container that is on.

        Args:
            event_key: Key code reported by the key hook.
        """
        if is_key_pressed(self.__renderer, event_key):
            for events_container in self.__events_containers:
                if events_container:
                    with self.__lock:
                        events_container.run(event_key)

    def add_container(self, container: EventContainer) -> None:
        """Add a container to receive key presses.

        Args:
            container: Container to register.
        """
        self.__events_containers.append(container)


__all__ = ["EventHandler"]
