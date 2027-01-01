from src.core import BaseImage, Engine, ImageType, RgbColors
from ...instructions_scene.instructions_state import TutorialStep
from ...instructions_scene.result_component import (
    Message,
    ResultButton,
    Status,
)


class ResultOverlay:
    """Share the result controls and score between both endings."""

    def __init__(
        self, engine: Engine, parent: BaseImage, status: Status
    ) -> None:
        self.__engine = engine
        self.__background = (
            engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=1.0,
                height=1.0,
                position=(0.0, 0.0),
            )
            .set_parent(parent)
            .create()
        )
        self.__background.set_background_color(RgbColors.BLACK_TRANS)
        self.__message = Message(
            engine=engine,
            parent=self.__background,
            message="You Did It!"
            if status == TutorialStep.VICTORY
            else "Almost There!",
            color=RgbColors.GREEN
            if status == TutorialStep.VICTORY
            else RgbColors.RED,
            status=status,
        )
        self.__buttons = [
            ResultButton(
                engine=engine,
                parent=self.__background,
                title=title,
                width=width,
                height=0.12,
                position=(0.5, y),
                status=status,
            )
            for title, width, y in (
                ("Restart", 0.40, 0.45),
                ("BACK TO MENU", 0.42, 0.56),
            )
        ]
        self.__selected = 0
        self.__visible = False

    @property
    def restart_selected(self) -> bool:
        """Return the destination chosen for after score entry."""
        return self.__selected == 0

    def change_active_button(self) -> None:
        """Move the highlight between the two choices."""
        if self.__visible:
            self.__buttons[self.__selected].toggle_background()
            self.__selected = 1 - self.__selected
            self.__buttons[self.__selected].toggle_background()

    def mount(self, score: int) -> None:
        """Start with Restart highlighted, as in the instructions scene."""
        if self.__visible:
            return
        self.__visible = True
        label = f"FINAL SCORE {score}"
        size = min(
            self.__background.height * 0.05,
            self.__background.width * 0.85 / len(label),
        )
        self.__background.add_text(
            self.__engine.new_text(
                text=label,
                color=RgbColors.WHITE,
                font_size=max(1, int(size)),
                lettere_spacing=0,
            ).to_center(),
            position=(0.5, 0.76),
        )
        self.__background.mount()
        self.__message.mount()
        self.__buttons[self.__selected].toggle_background()
        for button in self.__buttons:
            button.mount()

    def unmount(self) -> None:
        """Hide the result before displaying the name prompt."""
        if not self.__visible:
            return
        self.__visible = False
        self.__buttons[self.__selected].toggle_background()
        for button in self.__buttons:
            button.unmount()
        self.__message.unmount()
        self.__background.unmount()

    def render(self) -> None:
        """Static result menus need no per-frame updates."""


class DefeatOverlay(ResultOverlay):
    """Show the red defeat menu."""

    def __init__(self, engine: Engine, parent: BaseImage) -> None:
        super().__init__(engine, parent, TutorialStep.DEFEAT)
