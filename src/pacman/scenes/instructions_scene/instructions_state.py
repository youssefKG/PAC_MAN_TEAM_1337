from typing import Annotated, TypeAlias, Literal
from enum import Enum, auto
from dataclasses import dataclass, field
from src.core import Key


PositionColRowType: TypeAlias = tuple[
    Annotated[int, "col"], Annotated[int, "row"]
]
"""Represent a grid position using column and row coordinates."""


class TutorialStep(Enum):
    """Represent the different steps of the tutorial progression."""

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
    GAME_OVER = auto()


class TutorialState(Enum):
    """Represent the current lifecycle state of the tutorial."""

    INACTIVE = auto()  # Tutorial has not started
    ACTIVE = auto()


class EndOfGameStatus(Enum):
    NO_HEARTS = auto()
    TIME_EXPIRED = auto()
    COLLECT_ALL_GUMS = auto()

@dataclass(frozen=False, slots=True)
class InstructionsState:
    """Store the state and configuration of the tutorial.

    Maintain tutorial progression, player interactions, maze generation,
    collectible tracking, timers, remaining lives, and scoring information.
    """

    # ------------- START STATE --------------------
    tutorial_step: TutorialStep = TutorialStep.MOVEMENT
    """Identify the current step in the tutorial sequence."""

    tutorial_state: TutorialState = TutorialState.INACTIVE
    """Indicate whether the tutorial is active or inactive."""

    is_game_play_activated: bool = False
    """Indicate whether gameplay has been activated."""

    is_maze_generated: bool = False
    """Indicate whether the tutorial maze has been generated."""

    pressed_keys: list[tuple[Key, Key]] = field(default_factory=list)
    """Store the registered pairs of pressed keys."""

    total_hearts: int = 1
    """Define the initial number of player hearts."""

    consumed_hearts: int = 0
    """Track the number of hearts consumed by the player."""
    # ------------- END STATE --------------------

    # -------------------- START GUMS ---------------
    total_pacgums: int = 0
    """Store the total number of regular Pac-Gums in the maze."""

    eaten_gums_counter: int = 0
    """Track the number of regular Pac-Gums collected."""

    is_super_pacgum_collected: bool = False
    """Indicate whether a Super Pac-Gum has been collected."""

    total_super_pacgums: int = 4
    """Store the total number of Super Pac-Gums in the maze."""
    # -------------------- END GUMS ---------------

    # ----------------START TIME -------------------------
    time_to_respawn: float = 3.0
    """Define the duration required for the player to respawn."""

    respawn_time_counter: float = 0.0
    """Track the elapsed time during the respawn process."""

    total_time: int = 10
    """Define the total available gameplay duration."""

    time_counter: float = 0.0
    """Track the elapsed gameplay time."""

    super_pacgum_time: int = 10
    """Define the duration of the Super Pac-Gum effect."""

    super_pacgum_remaining_time: float = 0.0
    """Track the remaining duration of the Super Pac-Gum effect."""
    # ---------------- END TIME -------------------------

    # ----------------- START SCORES ---------------------
    ghost_score: int = 10
    """Define the points awarded for defeating a ghost."""

    score_per_pacgum: int = 15
    """Define the points awarded for collecting a regular Pac-Gum."""

    score_per_super_pacgum: int = 30
    """Define the points awarded for collecting a Super Pac-Gum."""

    score: int = 0
    """Track the player's accumulated score."""
    
    is_ghost_got_eaten: bool = False
    end_of_game_status: EndOfGameStatus = EndOfGameStatus.NO_HEARTS
    # ----------------- START SCORES ---------------------
