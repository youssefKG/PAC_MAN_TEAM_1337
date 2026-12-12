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
    COLLECT_GUM = "Collect all the small dots\nscattered throughout the\nmaze to earn points."
    COLLECT_SUPER_GUM = "Eat a Super Gum to gain\nhe power to defeat ghosts\ntemporarily!"
    GHOST_ACTIVATION = "The ghosts are awake! Stay\nalert and use the maze to escape\nthem."
    DEFEAT = "Oh no! A ghost caught you!\nBetter luck next time."
    VICTORY = "Congratulations! You cleared\nthe maze and collected all the gum.\nYou win!"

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
                font_size=int(self.__dialogue.width * .03),
                lettere_spacing=0,
                color=RgbColors.BLACK,
                text=DialogueText.MOVEMENT.value
            ),
            position=(.04, .12)
        )
        self.__is_mounted: bool = True

    def update(self, elapsed_time: float) -> None:
        if self.__is_mounted:
            self.__guide_character.update(elapsed_time)

    def __update_dialogue(self) -> None:
        text: str
        match self.__instructions_state.tutorial_step:
            case TutorialStep.MOVEMENT:
                text = DialogueText.MOVEMENT.value
            case TutorialStep.COLLECT_GUM:
                text = DialogueText.COLLECT_GUM.value
            case TutorialStep.COLLECT_SUPER_GUM:
                text = DialogueText.COLLECT_SUPER_GUM.value
            case TutorialStep.GHOST_ACTIVATION:
                text = DialogueText.GHOST_ACTIVATION.value
            case TutorialStep.VICTORY:
                text = DialogueText.VICTORY.value
            case TutorialStep.DEFEAT:
                text = DialogueText.DEFEAT.value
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
                width=0.7,
                height=0.13,
                path="src/assests/dialogue/dialogue.png",
                position=(.2, .5)
            ).set_parent(self.__guide_background).center_y().create()
        return dialogue_message

    def unmount(self) -> None:
        self.__guide_background.hide_all()
        self.__is_mounted = False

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
        self.__is_mounted = True

    def __update_text(self, text: str) -> None:
        self.__dialogue.update_text(
            text=self.__engine.new_text(
                font_size=int(self.__dialogue.width * .03),
                lettere_spacing=0,
                color=RgbColors.BLACK,
                text=text
            ),
            position=(.04, .12)
        )
