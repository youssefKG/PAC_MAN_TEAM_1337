from enum import Enum
from src.mlx.libmlx import RendererType, key_hook, is_key_pressed
from typing import Callable, Annotated
from uuid import uuid4
from threading import Lock


class Key(Enum):
    SPACE           = 32
    SLASH           = 47
    B               = 66
    C               = 67
    E               = 69
    F               = 70
    G               = 71
    H               = 72
    I               = 73
    J               = 74
    K               = 75
    L               = 76
    M               = 77
    N               = 78
    O               = 79
    P               = 80
    Q               = 81
    R               = 82
    ENTER           = 257
    BACKSPACE       = 259
    DOWN            = 264
    UP              = 265
    RIGHT           = 262
    ESC             = 256
    LEFT            = 263
    W               = 87
    D               = 68
    A               = 65
    S               = 83
    T               = 84
    U               = 85
    V               = 86
    X               = 88
    Y               = 89
    Z               = 90

class EventContainer:
    def __init__(self) -> None:
        self.__id: str = str(uuid4)
        self.__is_on: bool = False
        self.__events_handlers: dict[
            Annotated[int, "event key"], Callable[[], None]
        ] = dict()

    def on(self) -> None:
        self.__is_on = True

    def off(self) -> None:
        self.__is_on = False

    def run(self, key: int) -> None:
        if self.__is_on:
            if key in self.__events_handlers:
                self.__events_handlers[key]()

    def add_event(self, *, key: Key, callback: Callable[[], None]) -> None:
        self.__events_handlers[key.value] = callback

    def __bool__(self) -> bool:
        return self.__is_on


class EventHandler:
    def __init__(self, renderer: RendererType, lock: Lock) -> None:
        self.__renderer: RendererType = renderer
        self.__events_containers: list[EventContainer] = list()
        self.__lock: Lock = lock

    def receive(self) -> None:
        key_hook(self.__renderer, self.__receive)

    def __receive(self, event_key: int) -> None:
        if is_key_pressed(self.__renderer, event_key):
            for events_container in self.__events_containers:
                if events_container:
                    with self.__lock:
                        events_container.run(event_key)

    def add_container(self, container: EventContainer) -> None:
        self.__events_containers.append(container)


__all__ = ["EventHandler"]
