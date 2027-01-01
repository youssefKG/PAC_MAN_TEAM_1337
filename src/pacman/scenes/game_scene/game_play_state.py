from enum import Enum, auto


class GamePlayState(Enum):
    START = auto()
    NEXT_LEVEL = auto()
    RUNNING = auto()
    CHASING = auto()
    PACMAN_RESPAWN = auto()
    PAUSED = auto()
    VICTORY = auto()
    DEFEAT = auto()
    INPUT = auto()
    CHEAT = auto()
