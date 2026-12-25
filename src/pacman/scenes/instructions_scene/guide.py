from enum import Enum
from src.core import (
    Engine,
    ImageType,
    PixelImage,
    FrameImage,
    RgbColors,
    PngImage
)
from .instructions_state import InstructionsState, TutorialStep

#FIXME: fix the bug when  unmounting the scene and the guide is hidden and mouting it again the guide must be hidden but is still show up
class DialogueText(str, Enum):
    MOVEMENT = "Use the arrow keys or WASD \nto move Pac-Man through\nthe maze."
    PACGUM = "Collect all the small dots\nscattered throughout the\nmaze to earn points."
    SUPER_PACGUM = "Eat a Super Gum to gain\nthe power to defeat ghosts\ntemporarily!"
    GHOST_CHASE = "The ghosts are chasing you!\nKeep moving and use the maze\nto avoid getting caught."
    GHOST_EATEN = "Great job! You ate a ghost!\nRemember, ghosts can be defeated\nwhile Super Gum is active."
    PLAYER_RESPAWN = "You lost a heart, but don't\n give up! You have respawned.\nGet back into the maze and keep\ngoing."
    DEFEAT = "Oh no! You lost all your hearts!\nA ghost caught you. Better luck next time!"
    VICTORY = "Congratulations! You cleared\nthe maze and collected all the gum.\nYou win!"
    GHOST_PURSUIT = "You're the hunter now! Chase\nthe ghosts and eat them while\nyour Super Gum power lasts!"
    EAT_SUPER_PACGUM = "Awesome! You ate a Super Gum!\nNow you have the power to chase\nand eat the ghosts!"
    TIME_ACTIVATION = "Look to your right! The timer has\nstarted. Collect all the gums before\ntime runs out!"


DIALOGUE_TEXT_FONT_SIZE = .027


class Guide:
    def __init__(
        self
         ,
         /,
         *,
         engine: Engine,
         parent: PixelImage,
         instructions_state: InstructionsState
     ) -> None:
        self.__engine: Engine = engine
        self.__parent: PixelImage = parent
        self.__guide_background: PixelImage = self.__new_guide_background()
        self.__guide_character: FrameImage = self.__new_guide_character()
        self.__dialogue: PngImage = self.__new_dialogue()
        self.__instructions_state: InstructionsState = instructions_state
        self.__dialogue.add_text(
            text=self.__engine.new_text(
                font_size=int(self.__dialogue.width * DIALOGUE_TEXT_FONT_SIZE),
                lettere_spacing=0,
                color=RgbColors.BLACK,
                text=DialogueText.MOVEMENT.value
            ),
            position=(.04, .12)
        )

    def delete(self) -> None:
        self.__dialogue.delete()
        self.__guide_character.delete()
        self.__guide_background.delete()

    def update(self) -> None:
        pass

    def render(self) -> None:
        self.__guide_character.render()

    def __update_dialogue(self) -> None:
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
            case TutorialStep.VICTORY:
                text = DialogueText.VICTORY.value
            case TutorialStep.DEFEAT:
                text = DialogueText.DEFEAT.value
            case TutorialStep.EAT_SUPER_PACGUM:
                text = DialogueText.EAT_SUPER_PACGUM.value
            case TutorialStep.TIME_ACTIVATION:
                text = DialogueText.TIME_ACTIVATION.value
            case _:
                pass
            # ----------------- END GAME END -------------

        self.__update_text(text)

    def __new_guide_background(self) -> PixelImage:
        maze_background: PixelImage = self.__engine.new_image(
            width=1.,
            height=1.,
            image_type=ImageType.PIXEL_IMAGE,
            position=(0., 0.)
        ).set_parent(self.__parent).create()
        maze_background.set_background_color(RgbColors.BLACK_TRANS)
        return maze_background

    def __new_dialogue(self) -> PngImage:
        dialogue_message: PngImage = self.__engine.new_image(
            image_type=ImageType.PNG_IMAGE,
            width=0.8,
            height=0.13,
            path="src/assests/dialogue/dialogue_white.png",
            position=(.15, .5)
        ).set_parent(self.__guide_background).center_y().create()
        return dialogue_message

    def unmount(self) -> None:
        self.__guide_background.hide_all()

    def __new_guide_character(self) -> FrameImage:
        return self.__engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=.2,
            height=.3,
            time_per_frame=0.2,
            path="src/assests/idle.png",
            position=(.1, .5),
            frames=4
        ).set_parent(self.__guide_background).to_center().create()

    def mount(self) -> None:
        self.__update_dialogue()
        self.__guide_background.display_all()

    def __update_text(self, text: str) -> None:
        self.__dialogue.update_text(
            text=self.__engine.new_text(
                font_size=int(self.__dialogue.width * DIALOGUE_TEXT_FONT_SIZE),
                lettere_spacing=0,
                color=RgbColors.BLACK,
                text=text
            ),
            position=(.04, .12)
        )

    def set_instructions_state(self, new_instructions_state: InstructionsState) -> None:
        self.__instructions_state = new_instructions_state
