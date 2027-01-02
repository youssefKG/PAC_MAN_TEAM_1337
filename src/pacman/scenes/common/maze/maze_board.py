from src.core import (
    FrameImage,
    PixelImage,
    GridImage,
    Engine,
    ImageType,
    RgbColors,
    Container,
    BaseImage,
)
from dataclasses import dataclass
from src.pacman.scenes.common.maze.maze import Maze

_CAPSULE_WIDTH = 0.1
_SCATTERED_HEART_FRAMES = 10
_CAPSULE_HEIGHT = 0.4


@dataclass(frozen=False, slots=True)
class MazeBoardState:
    total_score: int = 0
    total_time: int = 0
    total_hearts: int = 0
    total_pacgums: int = 0
    time_per_super_pacgum: int = 0


class _SuperPacgumTimer:

    __Y_POS: float = 0.19
    __LEFT_X_POS: float = 0.1
    __RIGHT_X_POS: float = 0.9
    __BAR_WIDTH = 0.01
    __BAR_HEIGHT = 0.62

    def __init__(
        self, engine: Engine, maze_wrapper: BaseImage, total_time: int
    ) -> None:
        self.__engine: Engine = engine
        self.__maze_wrapper: BaseImage = maze_wrapper
        self.__left_bar: PixelImage = self.__new_bar(
            self.__LEFT_X_POS, self.__Y_POS
        )
        self.__right_bar: PixelImage = self.__new_bar(
            self.__RIGHT_X_POS, self.__Y_POS
        )
        self.__total_time: int = total_time
        self.__time_passed: float = total_time
        self.__start_y: float = 0.0
        self.__end_y: float = 0.0

    def __new_bar(self, x: float, y: float) -> PixelImage:
        bar: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.01,
                height=0.62,
                position=(x, y),
            )
            .set_parent(self.__maze_wrapper)
            .create()
        )
        bar.set_background_color(RgbColors.BLACK)
        return bar

    def mount(self) -> None:
        self.__left_bar.mount()
        self.__right_bar.mount()

    def unmount(self) -> None:
        self.__left_bar.unmount()
        self.__right_bar.unmount()

    def set_time(self) -> None:
        for bar in (self.__left_bar, self.__right_bar):
            bar.set_background_color(RgbColors.ORANGE)
            bar.set_background_color(RgbColors.ORANGE)
        self.__time_passed = 0.0
        self.__end_y = 0

    def render(self) -> None:
        if self.__time_passed < self.__total_time:
            self.__time_passed += self.__engine.elapsed_time
            self.__end_y = (
                self.__time_passed * self.__left_bar.height / self.__total_time
            )
            for bar in (self.__left_bar, self.__right_bar):
                bar.np_put_pixel(
                    start_x=0,
                    end_x=bar.width,
                    start_y=int(self.__start_y),
                    end_y=int(self.__end_y),
                    color=RgbColors.TRANSPARENT,
                )

    def clear(self) -> None:
        for bar in (self.__left_bar, self.__right_bar):
            bar.np_put_pixel(
                start_x=0,
                end_x=bar.width,
                start_y=0,
                end_y=bar.height,
                color=RgbColors.TRANSPARENT,
            )


class _HeartsCapsuleComponent:
    def __init__(
        self, engine: Engine, maze_wrapper: BaseImage, total_hearts: int
    ) -> None:
        self.__total_hearts: int = total_hearts
        self.__engine: Engine = engine
        self.__parent: BaseImage = maze_wrapper
        self.__hearts_container: GridImage = self.__new_hearts_container()
        self.__hearts_background: PixelImage = self.__new_hearts_background()
        self.__hearts: list[FrameImage] = self.__new_hearts()
        self.__scattered_heart: FrameImage | None = None
        self.__scattered_heart_frame_counter: int = 0

    def mount(self) -> None:
        self.__hearts_container.mount()
        self.__hearts_container.mount()
        self.__hearts_background.mount()
        for heart in self.__hearts:
            heart.mount()

    def unmount(self) -> None:
        self.__hearts_container.unmount()
        self.__hearts_container.unmount()
        self.__hearts_background.unmount()
        for heart in self.__hearts:
            heart.unmount()

    def __new_hearts(self) -> list[FrameImage]:
        heart_height: int = int(
            self.__hearts_background.height / self.__total_hearts
        )
        position_x: int = int(self.__hearts_background.width / 2)
        hearts: list[FrameImage] = [
            self.__engine.new_image(
                width=1.0,
                height=heart_height,
                time_per_frame=0.2,
                path="src/assests/frames/heart.png",
                frames=5,
                image_type=ImageType.FRAME_IMAGE,
                position=(position_x, idx * heart_height),
            )
            .set_parent(self.__hearts_background)
            .center_x()
            .create()
            for idx in range(self.__total_hearts)
        ]
        return hearts

    def __new_hearts_background(self) -> PixelImage:
        game_board_background: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.75,
                height=0.75,
                position=(0.5, 0.5),
            )
            .set_parent(self.__hearts_container)
            .to_center()
            .create()
        )
        game_board_background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return game_board_background

    def __new_hearts_container(self) -> GridImage:
        width: int = int(self.__parent.width * 0.1)
        return (
            self.__engine.new_image(
                width=_CAPSULE_WIDTH,
                height=_CAPSULE_HEIGHT,
                image_type=ImageType.GRID_IMAGE,
                row=3,
                col=3,
                total_cols=5,
                total_rows=4,
                path="src/assests/menu/green_menu.png",
                position=(
                    -width + int(self.__parent.width * 0.02),
                    int(self.__parent.height / 2),
                ),
            )
            .set_parent(self.__parent)
            .center_y()
            .create()
        )

    def pop_heart(self) -> None:
        if len(self.__hearts) > 0 and self.__scattered_heart is None:
            poped_heart: FrameImage = self.__hearts.pop()
            poped_heart.delete()
            self.__scattered_heart = self.__new_scattered_heart()
            self.__scattered_heart.mount()
            self.__scattered_heart_frame_counter = 0

    def generate_new_hearts(self) -> None:
        if len(self.__hearts) == 0:
            self.__hearts = self.__new_hearts()
            for heart in self.__hearts:
                heart.mount()

    def render(self) -> None:
        for heart in self.__hearts:
            heart.render()
        if self.__scattered_heart is not None:
            if self.__scattered_heart_frame_counter >= _SCATTERED_HEART_FRAMES:
                self.__scattered_heart.delete()
                self.__scattered_heart = None
            else:
                self.__scattered_heart.render()
                self.__scattered_heart_frame_counter += 1

    def __new_scattered_heart(self) -> FrameImage:
        heart_height: int = int(
            self.__hearts_background.height / self.__total_hearts
        )
        position_x: int = int(self.__hearts_background.width / 2)
        return (
            self.__engine.new_image(
                width=1.0,
                height=heart_height,
                time_per_frame=0.06,
                path="src/assests/frames/scattered_heart.png",
                frames=6,
                image_type=ImageType.FRAME_IMAGE,
                position=(position_x, len(self.__hearts) * heart_height),
            )
            .set_parent(self.__hearts_background)
            .center_x()
            .create()
        )

    def update_total_hearts(self, total_hearts: int) -> None:
        self.__total_hearts = total_hearts
        for heart in self.__hearts:
            heart.delete()
        self.__hearts = self.__new_hearts()
        for heart in self.__hearts:
            heart.mount()


class _TimeCapsuleComponent:
    def __init__(
        self, engine: Engine, maze_wrapper: GridImage, capsule_time: float
    ) -> None:
        self.__engine: Engine = engine
        self.__parent: GridImage = maze_wrapper
        self.__time_capsule_container: GridImage = (
            self.__new_time_capsule_container()
        )
        self.__time_capsule_background: PixelImage = (
            self.__new_capsule_time_background()
        )
        self.__capsule_time: float = capsule_time
        self.__sandclock: FrameImage = (
            self.__engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=1.0,
                height=0.4,
                position=(0.5, 0.5),
                time_per_frame=0.1,
                frames=5,
                path="src/assests/frames/sandclock.png",
            )
            .set_parent(self.__time_capsule_background)
            .to_center()
            .create()
        )
        self.__is_paused: bool = False
        self.__time_passed: float = 0.0

    def mount(self) -> None:
        self.__time_capsule_container.mount()
        self.__time_capsule_background.mount()
        self.__sandclock.mount()

    def unmount(self) -> None:
        self.__time_capsule_container.unmount()
        self.__time_capsule_background.unmount()
        self.__sandclock.unmount()

    def __new_capsule_time_background(self) -> PixelImage:
        game_board_background: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.75,
                height=0.75,
                position=(0.5, 0.5),
            )
            .set_parent(self.__time_capsule_container)
            .to_center()
            .create()
        )
        game_board_background.set_background_color(RgbColors.GREEN)
        return game_board_background

    def __new_time_capsule_container(self) -> GridImage:
        x, y = (
            self.__parent.width - int(self.__parent.width * 0.02),
            int(self.__parent.height / 2),
        )
        return (
            self.__engine.new_image(
                width=_CAPSULE_WIDTH,
                height=_CAPSULE_HEIGHT,
                image_type=ImageType.GRID_IMAGE,
                row=3,
                col=3,
                total_cols=5,
                total_rows=4,
                path="src/assests/menu/green_menu.png",
                position=(x, y),
            )
            .set_parent(self.__parent)
            .center_y()
            .create()
        )

    def render(self) -> None:
        if self.__time_passed >= self.__capsule_time or self.__is_paused:
            return
        elapsed_time: float = self.__engine.elapsed_time
        start_x: int = 0
        end_x: int = self.__time_capsule_container.width
        start_y: int = int(
            (self.__time_passed * self.__time_capsule_background.height)
            / self.__capsule_time
        )
        end_y: int = start_y + int(
            (elapsed_time * self.__time_capsule_background.height)
            / self.__capsule_time
        )
        self.__time_capsule_background.np_put_pixel(
            start_x=start_x,
            end_x=end_x,
            start_y=start_x,
            end_y=end_y,
            color=RgbColors.TRANSPARENT_GREEN,
        )
        self.__time_passed += elapsed_time
        self.__sandclock.render()

    def update_total_time(self, total_time: int) -> None:
        self.__capsule_time = total_time
        self.__time_capsule_background.set_background_color(RgbColors.GREEN)
        self.__time_passed = 0.0

    def start(self) -> None:
        self.__is_paused = False

    def pause(self) -> None:
        self.__is_paused = True

    @property
    def time_passed(self) -> float:
        return self.__time_passed


class _Banner:
    def __init__(
        self,
        engine: Engine,
        parent: BaseImage,
        width: float,
        height: float,
        position: tuple[float | int, float | int],
        text: str,
    ) -> None:
        self.__engine: Engine = engine
        self.__parent: BaseImage = parent
        self.__width: float = width
        self.__height: float = height
        self.__position: tuple[float | int, float | int] = position
        self.__text: str = text
        self.__container: GridImage = self.__new_container()
        self.__text_container: PixelImage = self.__new_text_container()

    def __new_container(self) -> GridImage:
        return (
            self.__engine.new_image(
                image_type=ImageType.GRID_IMAGE,
                width=self.__width,
                height=self.__height,
                col=1,
                row=1,
                total_cols=5,
                total_rows=4,
                path="src/assests/menu/green_menu.png",
                position=self.__position,
            )
            .set_parent(self.__parent)
            .center_x()
            .create()
        )

    def __new_text_container(self) -> PixelImage:
        text_container: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.8,
                height=0.8,
                position=(0.5, 0.5),
            )
            .set_parent(self.__container)
            .to_center()
            .create()
        )
        text_container.set_background_color(RgbColors.GREEN)
        text_container.add_text(
            text=self.__engine.new_text(
                text=self.__text,
                color=RgbColors.WHITE,
                font_size=int(text_container.height) * 0.3,
                lettere_spacing=0,
            ).to_center(),
            position=(0.5, 0.5),
        )
        return text_container

    def mount(self) -> None:
        self.__container.mount()
        self.__text_container.mount()

    def unmount(self) -> None:
        self.__container.unmount()
        self.__text_container.unmount()


class _PacgumCapsule:
    def __init__(
        self, engine: Engine, maze_wrapper: GridImage, total_pacgums: int
    ) -> None:
        self.__engine: Engine = engine
        self.__maze_wrapper: GridImage = maze_wrapper
        self.__total_pacgums: int = total_pacgums
        self.__eaten_pacgums: int = 0
        self.__container: GridImage = self.__new_container()
        self.__pacgums_background: PixelImage = self.__new_score_background()
        self.__total_pacgums_part: Container = self.__new_total_pacgums_part()
        self.__eaten_pacgums_part: Container = self.__new_eaten_pacgums_part()
        self.__banner: _Banner = _Banner(
            engine=self.__engine,
            parent=self.__container,
            width=0.7,
            height=0.8,
            text="PACGUMS",
            position=(0.5, -0.76),
        )

    def mount(self) -> None:
        for component in (
            self.__container,
            self.__pacgums_background,
            self.__eaten_pacgums_part,
            self.__total_pacgums_part,
            self.__banner,
        ):
            component.mount()

    def unmount(self) -> None:
        for component in (
            self.__container,
            self.__pacgums_background,
            self.__eaten_pacgums_part,
            self.__total_pacgums_part,
            self.__banner,
            self.__container,
        ):
            component.unmount()

    def __new_eaten_pacgums_part(self) -> Container:
        eaten_pacgums_part: Container = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=int(self.__pacgums_background.width * 0.5),
                height=1.0,
                position=(0.0, 0.0),
            )
            .set_parent(self.__pacgums_background)
            .create()
        )
        text: str = f"/{self.__total_pacgums}"
        eaten_pacgums_part.add_text(
            text=self.__engine.new_text(
                text=str(self.__eaten_pacgums),
                color=RgbColors.WHITE,
                font_size=int((eaten_pacgums_part.width * 0.8) / len(text)),
                lettere_spacing=0,
            ).to_center(),
            position=(0.5, 0.5),
        )
        return eaten_pacgums_part

    def __new_total_pacgums_part(self) -> Container:
        total_pacgums_part: Container = (
            self.__engine.new_image(
                image_type=ImageType.CONTAINER,
                width=0.5,
                height=1.0,
                position=(0.5, 0.0),
            )
            .set_parent(self.__pacgums_background)
            .create()
        )
        text: str = f"/{self.__total_pacgums}"
        total_pacgums_part.add_text(
            text=self.__engine.new_text(
                text=text,
                font_size=int(
                    total_pacgums_part.width / len(str(self.__total_pacgums))
                ),
                lettere_spacing=0,
                color=RgbColors.WHITE,
            ).to_center(),
            position=(0.5, 0.5),
        )
        return total_pacgums_part

    def __new_container(self) -> GridImage:
        pacgums_container_height: int = int(self.__maze_wrapper.height * 0.08)
        score_container: GridImage = (
            self.__engine.new_image(
                width=0.4,
                height=0.1,
                image_type=ImageType.GRID_IMAGE,
                row=1,
                col=1,
                total_rows=4,
                total_cols=5,
                path="src/assests/menu/green_menu.png",
                position=(
                    int(self.__maze_wrapper.width / 2),
                    -pacgums_container_height,
                ),
            )
            .set_parent(self.__maze_wrapper)
            .center_x()
            .create()
        )
        return score_container

    def __new_score_background(self) -> PixelImage:
        score_background: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.75,
                height=0.75,
                position=(0.5, 0.5),
            )
            .set_parent(self.__container)
            .to_center()
            .create()
        )
        score_background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return score_background

    def update_eaten_pacgums(self, eaten_pacgums: int) -> None:
        if eaten_pacgums <= self.__total_pacgums:
            self.__eaten_pacgums_part.update_text(
                text=self.__engine.new_text(
                    color=RgbColors.WHITE,
                    text=f"{eaten_pacgums}",
                    font_size=int(
                        (self.__eaten_pacgums_part.width * 0.8)
                        / len(str(self.__total_pacgums))
                    ),
                    lettere_spacing=0,
                ).to_center(),
                position=(0.5, 0.5),
            )
            end_x: int = int(
                self.__eaten_pacgums
                * self.__pacgums_background.width
                / self.__total_pacgums
            )
            self.__pacgums_background.np_put_pixel(
                start_x=0,
                end_x=end_x,
                start_y=0,
                end_y=self.__pacgums_background.height,
                color=RgbColors.GREEN,
            )

    def update_total_pacgums(self, total_pacgums: int) -> None:
        self.__total_pacgums = total_pacgums
        self.__total_pacgums_part.update_text(
            text=self.__engine.new_text(
                color=RgbColors.WHITE,
                text=f"{self.__total_pacgums}",
                font_size=int(
                    (self.__total_pacgums_part.width * 0.8)
                    / len(str(total_pacgums))
                ),
                lettere_spacing=0,
            ).to_center(),
            position=(0.5, 0.5),
        )
        self.__pacgums_background.np_put_pixel(
            start_x=0,
            end_x=self.__pacgums_background.width,
            start_y=0,
            end_y=self.__pacgums_background.height,
            color=RgbColors.TRANSPARENT_GREEN,
        )


class _ScoreCapsule:
    __MAX_SCORE: int = 999999999

    def __init__(self, engine: Engine, maze_wrapper: GridImage) -> None:
        self.__engine: Engine = engine
        self.__maze_wrapper: GridImage = maze_wrapper
        self.__score: int = 0
        self.__container: GridImage = self.__new_container()
        self.__banner: _Banner = _Banner(
            engine=self.__engine,
            parent=self.__container,
            position=(0.5, 0.94),
            width=0.7,
            height=0.7,
            text="SCORE",
        )
        self.__score_container: PixelImage = self.__new_score_container()

    def __new_container(self) -> GridImage:
        container: GridImage = (
            self.__engine.new_image(
                width=0.4,
                height=0.1,
                image_type=ImageType.GRID_IMAGE,
                row=1,
                col=1,
                total_rows=4,
                total_cols=5,
                path="src/assests/menu/green_menu.png",
                position=(
                    int(self.__maze_wrapper.width / 2),
                    int(
                        self.__maze_wrapper.height
                        - self.__maze_wrapper.height * 0.016
                    ),
                ),
            )
            .set_parent(self.__maze_wrapper)
            .center_x()
            .create()
        )
        return container

    def __new_score_container(self) -> PixelImage:
        score_container: PixelImage = (
            self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=0.75,
                height=0.75,
                position=(0.5, 0.5),
            )
            .set_parent(self.__container)
            .to_center()
            .create()
        )
        score_container.set_background_color(RgbColors.TRANSPARENT_GREEN)
        score_container.add_text(
            text=self.__engine.new_text(
                text=str(0),
                color=RgbColors.WHITE,
                font_size=int(
                    (score_container.width * 0.8) / len(str(self.__MAX_SCORE))
                ),
                lettere_spacing=0,
            ).to_center(),
            position=(0.5, 0.5),
        )
        return score_container

    def mount(self) -> None:
        for component in (
            self.__container,
            self.__banner,
            self.__score_container,
        ):
            component.mount()

    def unmount(self) -> None:
        for component in (
            self.__container,
            self.__banner,
            self.__score_container,
        ):
            component.unmount()

    def update_score(self, new_score: int) -> None:
        score_txt: str
        if new_score > self.__MAX_SCORE:
            score_txt = f"+{self.__MAX_SCORE}"
        else:
            score_txt = str(new_score)
        self.__score_container.update_text(
            text=self.__engine.new_text(
                text=score_txt,
                color=RgbColors.WHITE,
                font_size=int(
                    (self.__score_container.width * 0.8)
                    / len(str(self.__MAX_SCORE))
                ),
                lettere_spacing=0,
            ).to_center(),
            position=(0.5, 0.5),
        )


class MazeBoard:
    """Manages the maze board's HUD components and game state.

    Coordinates the score, time, and hearts capsules displayed on the
    maze board. Handles pausing and resuming updates, updating game
    statistics, and synchronizing the board with a new game state.
    """

    def __init__(
        self, engine: Engine, maze: Maze, state: MazeBoardState
    ) -> None:
        """Initialize the maze board and its HUD components.

        Args:
            engine: Engine instance used to manage game components.
            maze_wrapper: Grid image representing the maze board.
            state: Initial game state containing score, time, and hearts.
        """
        self.__engine: Engine = engine
        self.__maze_wrapper: GridImage = maze.maze_wrapper
        self.__state: MazeBoardState = state
        self.__hearts_capsule_component: _HeartsCapsuleComponent = (
            _HeartsCapsuleComponent(
                engine=self.__engine,
                maze_wrapper=self.__maze_wrapper,
                total_hearts=self.__state.total_hearts,
            )
        )
        self.__capsule_time_component: _TimeCapsuleComponent = (
            _TimeCapsuleComponent(
                engine=self.__engine,
                maze_wrapper=self.__maze_wrapper,
                capsule_time=self.__state.total_time,
            )
        )
        self.__pacgums_capsule: _PacgumCapsule = _PacgumCapsule(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper,
            total_pacgums=self.__state.total_pacgums,
        )
        self.__score_capsule: _ScoreCapsule = _ScoreCapsule(
            engine=self.__engine, maze_wrapper=self.__maze_wrapper
        )
        self.__super_pacgum_timer: _SuperPacgumTimer = _SuperPacgumTimer(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper,
            total_time=self.__state.time_per_super_pacgum,
        )

    @property
    def time_passed(self) -> float:
        return self.__capsule_time_component.time_passed

    def mount(self) -> None:
        for capsule in (
            self.__hearts_capsule_component,
            self.__capsule_time_component,
            self.__pacgums_capsule,
            self.__score_capsule,
            self.__super_pacgum_timer,
        ):
            capsule.mount()

    def unmount(self) -> None:
        for capsule in (
            self.__hearts_capsule_component,
            self.__capsule_time_component,
            self.__pacgums_capsule,
            self.__score_capsule,
            self.__super_pacgum_timer,
        ):
            capsule.unmount()

    def update_pacgums(self, pacgums: int) -> None:
        """Update the maximum available score.

        Args:
            new_total_score: New total score value.
        """
        self.__pacgums_capsule.update_eaten_pacgums(pacgums)

    def update_score(self, new_score: int) -> None:
        """Update the current score.

        Args:
            new_score: New score value.
        """
        self.__score_capsule.update_score(new_score)

    def render(self) -> None:
        self.__hearts_capsule_component.render()
        self.__capsule_time_component.render()
        self.__super_pacgum_timer.render()

    def generate_new_hearts(self) -> None:
        """Generate a new set of hearts."""
        self.__hearts_capsule_component.generate_new_hearts()

    def set_state(self, new_state: MazeBoardState) -> None:
        """Replace the current game state and reset HUD components.

        Updates the score, hearts, and time capsules to reflect the
        values provided by the new state.

        Args:
            new_state: New game state to apply to the board.
        """
        self.__state = new_state

        # Reset score
        self.__pacgums_capsule.update_total_pacgums(self.__state.total_pacgums)
        self.__pacgums_capsule.update_eaten_pacgums(0)

        # Reset hearts
        self.__hearts_capsule_component.update_total_hearts(
            self.__state.total_hearts
        )
        self.__score_capsule.update_score(self.__state.total_score)

        # Reset time
        self.__capsule_time_component.update_total_time(
            self.__state.total_time
        )
        self.__super_pacgum_timer.clear()

    def pop_heart(self) -> None:
        """Remove one heart from the hearts capsule."""
        self.__hearts_capsule_component.pop_heart()

    def start_time(self) -> None:
        """Start the time capsule."""
        self.__capsule_time_component.start()
        self.__capsule_time_component.render()

    def start_hearts(self) -> None:
        self.__hearts_capsule_component.render()

    def pause_time(self) -> None:
        """Pause the time capsule."""
        self.__capsule_time_component.pause()

    def update(self) -> None: ...

    def start_super_pacgum_time(self) -> None:
        self.__super_pacgum_timer.set_time()
