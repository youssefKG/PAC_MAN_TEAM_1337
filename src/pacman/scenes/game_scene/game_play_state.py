from enum import Enum, auto


class GamePlayState(Enum):
    START = auto()
    PLAY = auto()
    PAUSE = auto()
    WIN = auto()
    LOSE = auto()
    STOP = auto()


class CheatModeState(Enum):
    IS_ACTIVE = auto()
    IS_INACTIVE = auto()


   

