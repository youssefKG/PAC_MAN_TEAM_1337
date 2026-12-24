from enum import Enum, auto
class GameState(Enum):
    START = auto()
    VICTORY = auto()
    DEFEAT = auto()
    SUPER_PACGUM_ACTIVATION = auto()
    RESPAWN = auto()
    CHASING = auto()
    RUNNING = auto()


state = GameState.START
pacgum_time: float = 0.
respawn_time: float = 0.


def update() -> None:
    match state:
        case GameState.START:
            render_start()
        case GameState.CHASING:
            if collide_super_pacgums:
                state = GameState.SUPER_PACGUM_ACTIVATION
            elif collide_ghost:
                state = GameState.RESPAWN
        case GameState.RUNNING:
            pass
        case GameState.VICTORY:
            pass
        case GameState.RESPAWN:
            pass
        case GameState.DEFEAT:
            pass
        case GameState.SUPER_PACGUM_ACTIVATION:
            pass

def render() -> None:
    match state:
        case GameState.START:
            render_start()
        case GameState.CHASING:
            pass
        case GameState.RUNNING:
            pass
        case GameState.VICTORY:
            pass
        case GameState.DEFEAT:
            pass
        case GameState.SUPER_PACGUM_ACTIVATION:
            pass
