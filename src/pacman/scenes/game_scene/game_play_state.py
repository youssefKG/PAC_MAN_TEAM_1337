from enum import Enum, auto


class GamePlayState(Enum):
    START = auto()
    RUNNING = auto()
    CHASING = auto()
    PACMAN_RESPAWN = auto()
    PAUSED = auto()
    VICTORY = auto()
    DEFEAT  = auto()
    INPUT = auto()
    CHEAT = auto()


class CheatModeState(Enum):
    IS_ACTIVE = auto()
    IS_INACTIVE = auto()


   

