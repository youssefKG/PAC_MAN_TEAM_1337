from typing import Annotated, TypeAlias
from enum import Enum, auto
from dataclasses import dataclass, field
from src.core import Key


PositionColRowType: TypeAlias = tuple[Annotated[int, "col"], Annotated[int, "row"]]


class TutorialStep(Enum):
    MOVEMENT = auto()
    PACGUM = auto()
    SUPER_PACGUM = auto()
    GHOST_CHASE = auto()
    GHOST_EATEN = auto()
    PLAYER_RESPAWN = auto()
    DEFEAT = auto()
    VICTORY = auto()
    GAME_PLAY = auto()
    EAT_SUPER_PACGUM = auto()
    RESPAWN_TIME_CLOCK = auto()
    SUPER_PACGUM_ACTIVATION = auto()
    TIME_ACTIVATION = auto()


class TutorialState(Enum):
    INACTIVE = auto()  # Tutorial has not started
    ACTIVE = auto()


@dataclass(frozen=False, slots=True)
class InstructionsState:
    eaten_gums_counter: int = 0
    tutorial_step: TutorialStep = TutorialStep.MOVEMENT
    tutorial_state: TutorialState = TutorialState.INACTIVE
    pressed_keys: list[tuple[Key, Key]] = field(default_factory=list)
    is_maze_generated: bool = False
    super_pacgum_time: int = 10
    super_pacgum_remaining_time: float = 0.0
    is_super_pacgum_collected: bool = False
    score_per_pacgum: int = 10
    total_score: int = 0
    score: int = 0
    total_time: int = 150
    total_hearts: int = 5
    consumed_hearts: int = 0
    time_counter: float = 0.0
    total_super_pacgums: int = 4
    score_per_super_pacgum: int = 20
    time_to_respawn: float = 5.0
    respawn_time_counter: float = 0.0
    is_game_play_activated: bool = False
    total_pacgums: int = 0
    ghost_score: int = 10
