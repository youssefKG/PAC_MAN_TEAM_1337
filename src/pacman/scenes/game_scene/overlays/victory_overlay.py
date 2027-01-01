from src.core import BaseImage, Engine, ImageType
from ...instructions_scene.instructions_state import TutorialStep
from ...instructions_scene.result_component import FIRE_WORK_FRAME_NUM
from .defeat_overlay import ResultOverlay


class VictoryOverlay(ResultOverlay):
    """Play the tutorial fireworks behind the green victory controls."""

    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        self.__fireworks = (
            engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=1.0,
                height=1.0,
                position=(0.0, 0.0),
                frames=FIRE_WORK_FRAME_NUM,
                time_per_frame=0.06,
                path="src/assests/frames/fire_work.png",
            )
            .set_parent(parent)
            .create()
        )
        super().__init__(engine, parent, TutorialStep.VICTORY)

    def mount(self, score: int) -> None:
        """Start the animation when the final level is cleared."""
        self.__fireworks.mount()
        super().mount(score)

    def render(self) -> None:
        """Advance the fireworks while waiting for a selection."""
        self.__fireworks.render()

    def unmount(self) -> None:
        """Hide the fireworks before score entry or menu navigation."""
        self.__fireworks.unmount()
        super().unmount()
