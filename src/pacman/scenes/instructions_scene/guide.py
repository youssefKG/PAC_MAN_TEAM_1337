"""Guide character and dialogue box shown during the tutorial."""

from enum import Enum
from src.core import (
    Engine,
    ImageType,
    PixelImage,
    FrameImage,
    RgbColors,
    PngImage,
    BaseImage,
)
from .instructions_state import InstructionsState, TutorialStep, EndOfGameStatus


class DialogueText(str, Enum):
    """Text of the in-game dialogue boxes.

    Each member is also a ``str``, so it can be passed directly to any
    function expecting a string. Newline characters mark where the text
    wraps on screen.

    Attributes:
        MOVEMENT: Explains the movement controls.
        PACGUM: Explains that collecting dots earns points.
        SUPER_PACGUM: Explains the effect of a Super Gum.
        GHOST_CHASE: Warns that the ghosts are chasing the player.
        GHOST_EATEN: Congratulates the player for eating a ghost.
        PLAYER_RESPAWN: Shown when the player loses a heart and respawns.
        DEFEAT: Shown when the player has lost all hearts.
        VICTORY: Shown when all the gums have been collected.
        GHOST_PURSUIT: Encourages the player to hunt the ghosts.
        EAT_SUPER_PACGUM: Shown when the player eats a Super Gum.
        TIME_ACTIVATION: Announces that the timer has started.
    """

    MOVEMENT = (
        "Use the arrow keys or WASD \nto move Pac-Man through\nthe maze."
    )
    PACGUM = (
        "Collect all the small dots\nscattered throughout the\n"
        "maze to earn points."
    )
    SUPER_PACGUM = (
        "Eat a Super Gum to gain\nthe power to defeat ghosts\ntemporarily!"
    )
    GHOST_CHASE = (
        "The ghosts are chasing you!\nKeep moving and use the maze\n"
        "to avoid getting caught."
    )
    GHOST_EATEN = (
        "Great job! You ate a ghost!\nRemember, ghosts can be defeated\n"
        "while Super Gum is active."
    )
    PLAYER_RESPAWN = (
        "You lost a heart, but don't\n give up! You have respawned.\n"
        "Get back into the maze and keep\ngoing."
    )
    DEFEAT_NO_HEARTS = (
        "Oh no! You lost all your hearts!\n"
        "A ghost caught you.\nBetter luck next time!"
    )
    DEFEAT_TIME_EXPIRED = (
        "Time's up!\n"
        "You ran out of time.\nBetter luck next time!"
    )
    VICTORY = (
        "Congratulations! You cleared\n"
        "the maze and collected all the gum.\nYou win!"
    )
    GHOST_PURSUIT = (
        "You're the hunter now! Chase\nthe ghosts and eat them while\n"
        "your Super Gum power lasts!"
    )
    EAT_SUPER_PACGUM = (
        "Awesome! You ate a Super Gum!\nNow you have the power to chase\n"
        "and eat the ghosts!"
    )
    TIME_ACTIVATION = (
        "Look to your right! The timer has\n"
        "started. Collect all the gums before\ntime runs out!"
    )


class Guide:
    """Overlay with an animated character explaining each step."""

    __DIALOGUE_TEXT_FONT_SIZE = 0.027

    def __init__(
        self,
        /,
        *,
        engine: Engine,
        parent: BaseImage,
        instructions_state: InstructionsState,
    ) -> None:
        """Create the background, character and dialogue box.

        Args:
            engine: Game engine used to create the elements.
            parent: Image that the overlay covers.
            instructions_state: Current state of the tutorial.
        """
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__guide_background: PixelImage = self.__new_guide_background()
        self.__guide_character: FrameImage = self.__new_guide_character()
        self.__dialogue: PngImage = self.__new_dialogue()
        self.__instructions_state: InstructionsState = instructions_state

    def delete(self) -> None:
        """Delete all of the guide's images."""
        self.__dialogue.delete()
        self.__guide_character.delete()
        self.__guide_background.delete()

    def render(self) -> None:
        """Update the character animation."""
        self.__guide_character.render()

    def __update_dialogue(self) -> None:
        """Show the message that matches the current tutorial step.

        Steps without a message get an empty text.
        """
        text: str = str()
        match self.__instructions_state.tutorial_step:
            # ----------------- PLAYER START -------------------
            case TutorialStep.MOVEMENT:
                text = DialogueText.MOVEMENT.value
            case TutorialStep.PLAYER_RESPAWN:
                text = DialogueText.PLAYER_RESPAWN.value

            # ----------- GUMS START -------------------
            case TutorialStep.PACGUM:
                text = DialogueText.PACGUM.value
            case TutorialStep.SUPER_PACGUM:
                text = DialogueText.SUPER_PACGUM.value
            # ----------------- PLAYER END -------------------

            # ---------- GHOST START ------------------
            case TutorialStep.GHOST_CHASE:
                text = DialogueText.GHOST_CHASE.value
            case TutorialStep.GHOST_EATEN:
                text = DialogueText.GHOST_EATEN.value
            # ---------------- GHOST END ----------------

            # ----------------- END GAME START -------------
            case TutorialStep.VICTORY | TutorialStep.DEFEAT:
                match self.__instructions_state.end_of_game_status:
                    case EndOfGameStatus.NO_HEARTS:
                        text = DialogueText.DEFEAT_NO_HEARTS.value
                    case EndOfGameStatus.TIME_EXPIRED:
                        text = DialogueText.DEFEAT_TIME_EXPIRED.value
                    case EndOfGameStatus.COLLECT_ALL_GUMS:
                        text = DialogueText.VICTORY.value
            case TutorialStep.EAT_SUPER_PACGUM:
                text = DialogueText.EAT_SUPER_PACGUM.value
            case TutorialStep.TIME_ACTIVATION:
                text = DialogueText.TIME_ACTIVATION.value
            case _:
                pass
            # ----------------- END GAME END -------------

        self.__update_text(text)

    def __new_guide_background(self) -> PixelImage:
        """Create the translucent background covering the parent.

        Returns:
            The background image.
        """
        maze_background: PixelImage = (
            self.__engine.new_image(
                width=1.0,
                height=1.0,
                image_type=ImageType.PIXEL_IMAGE,
                position=(0.0, 0.0),
            )
            .set_parent(self.__parent)
            .create()
        )
        maze_background.set_background_color(RgbColors.BLACK_TRANS)
        return maze_background

    def __new_dialogue(self) -> PngImage:
        """Create the dialogue box.

        Returns:
            The dialogue box image.
        """
        dialogue_message: PngImage = (
            self.__engine.new_image(
                image_type=ImageType.PNG_IMAGE,
                width=0.8,
                height=0.15,
                path="src/assests/dialogue/dialogue_white.png",
                position=(0.15, 0.5),
            )
            .set_parent(self.__guide_background)
            .center_y()
            .create()
        )
        return dialogue_message

    def mount(self) -> None:
        """Display the guide with the message for the current step."""
        self.__guide_background.mount()
        self.__guide_character.mount()
        self.__dialogue.mount()
        self.__update_dialogue()

    def unmount(self) -> None:
        """Hide the guide."""
        self.__guide_background.unmount()
        self.__guide_character.unmount()
        self.__dialogue.unmount()

    def __new_guide_character(self) -> FrameImage:
        """Create the animated guide character.

        Returns:
            The character animation.
        """
        return (
            self.__engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=0.2,
                height=0.3,
                time_per_frame=0.2,
                path="src/assests/frames/guide.png",
                position=(0.1, 0.5),
                frames=4,
            )
            .set_parent(self.__guide_background)
            .to_center()
            .create()
        )

    def __update_text(self, text: str) -> None:
        """Replace the text inside the dialogue box.

        Args:
            text: New message.
        """
        self.__dialogue.update_text(
            text=self.__engine.new_text(
                font_size=int(
                    self.__dialogue.width * self.__DIALOGUE_TEXT_FONT_SIZE
                ),
                lettere_spacing=0,
                color=RgbColors.BLACK,
                text=text,
            ),
            position=(0.04, 0.12),
        )

    def set_instructions_state(
        self, new_instructions_state: InstructionsState
    ) -> None:
        """Use a new tutorial state.

        The displayed message changes on the next ``mount``.

        Args:
            new_instructions_state: State to read from now on.
        """
        self.__instructions_state = new_instructions_state
