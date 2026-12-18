from typing import Annotated, TypeAlias
from enum import Enum, auto
from dataclasses import dataclass, field
from src.core import Key
from .instructions_maze import TOTAL_ROWS, TOTAL_COLS


PositionColRowType: TypeAlias = tuple[Annotated[int, "col"], Annotated[int, "row"]]
class TutorialStep(Enum):
    MOVEMENT = auto()
    COLLECT_GUM = auto()
    COLLECT_SUPER_GUM = auto()
    GHOST_ACTIVATION = auto()
    GHOST_CHASE = auto()
    GHOST_EATEN = auto()
    PLAYER_RESPAWN = auto()
    DEFEAT = auto()
    VICTORY = auto()

class TutorialState(Enum):
    INACTIVE = auto()       # Tutorial has not started
    ACTIVE = auto()

@dataclass(frozen=False)
class InstructionsState:
    eaten_gums_counter: int = 0
    tutorial_step: TutorialStep = TutorialStep.MOVEMENT
    tutorial_state: TutorialState = TutorialState.INACTIVE
    pressed_keys: list[tuple[Key, Key]] = field(default_factory= list)
    is_maze_generated: bool = False
    eaten_gums_col_row: list[PositionColRowType] = field(default_factory= list)
    pacman_steps_counter: int = 0
    total_pacgums: int = TOTAL_ROWS * TOTAL_COLS
    is_super_pacgum_collected: bool = False
    score_per_pacgum: int = 10
    total_score: int = 0
    score: int = 0
    total_time: int  = 1000
    total_hearts: int = 5
    consumed_hearts: int = 0
    super_pacgums_col_row: list[PositionColRowType] = field(default_factory=list)
    total_super_pacgums :int = 4
    score_per_super_pacgum: int = 20
