from enum import Enum, auto


class GamePlayState(Enum):
    START = auto()
    PLAY = auto()
    PAUSE = auto()
    WIN = auto()
    LOSE = auto()
    STOP = auto()
    INPUT = auto()
    END = auto()


class CheatModeState(Enum):
    IS_ACTIVE = auto()
    IS_INACTIVE = auto()


   

