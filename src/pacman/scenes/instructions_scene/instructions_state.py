from typing import Annotated
from enum import Enum, auto
from dataclasses import dataclass, field
from src.core import Key
from .instructions_maze import TOTAL_ROWS, TOTAL_COLS

class TutorialStep(Enum):
    MOVEMENT = auto()
    COLLECT_GUM = auto()
    COLLECT_SUPER_GUM = auto()
    GHOST_ACTIVATION = auto()
    GHOST_CHASE = auto()
    GHOST_EATEN = auto()
    PLAYER_RESPAWN = auto()
    COLLECT_LIFE = auto()
    GHOST_DEFEATED = auto()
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
    pressed_movement_key_counter: int = 0
    pressed_keys: list[tuple[Key, Key]] = field(default_factory=lambda: list())
    is_maze_generated: bool = False
    eaten_gums_row_col: list[
        tuple[
            Annotated[int, "row"],
            Annotated[int, "col"]
        ]
    ] = field(default_factory=lambda: list())
    pacman_steps_counter: int = 0
    total_pacgums: int = TOTAL_ROWS * TOTAL_COLS
    is_super_pacgum_collected: bool = False
    score_per_pacgum: int = 10
    total_score: int = 1000
    score: int = 0
    total_time: int  = 1000
    total_hearts: int = 8
    consumed_hearts: int = 0
