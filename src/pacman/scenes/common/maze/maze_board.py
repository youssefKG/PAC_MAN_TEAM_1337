from src.core import FrameImage, PixelImage, GridImage, Engine, ImageType, RgbColors
from dataclasses import dataclass
from src.pacman.scenes.common.maze.maze import Maze
import math

_CAPSULE_WIDTH = 0.1
_SCATTERED_HEART_FRAMES = 10
_CAPSULE_HEIGHT = .4

@dataclass(frozen=False, slots=True)
class MazeBoardState:
    total_score: int
    total_time: int
    total_hearts: int


class _HeartsCapsuleComponent:
    def __init__(self, engine: Engine, maze_wrapper: GridImage, total_hearts: int) -> None:
        self.__total_hearts: int = total_hearts
        self.__engine: Engine = engine
        self.__parent: GridImage = maze_wrapper
        self.__hearts_container: GridImage = self.__new_hearts_container()
        self.__hearts_background: PixelImage = self.__new_hearts_background()
        self.__hearts: list[FrameImage] = self.__new_hearts()
        self.__scattered_heart: FrameImage | None = None
        self.__scattered_heart_frame_counter: int = 0

    def __new_hearts(self) -> list[FrameImage]:
        heart_height: int = int(self.__hearts_background.height / self.__total_hearts)
        position_x: int = int(self.__hearts_background.width / 2)
        hearts: list[FrameImage] = [
            self.__engine.new_image(
                width=1.,
                height=heart_height,
                time_per_frame=.2,
                path="src/assests/frames/heart.png",
                frames=5,
                image_type=ImageType.FRAME_IMAGE,
                position=(position_x, idx * heart_height)
            )
            .set_parent(self.__hearts_background)
            .center_x()
            .create() for idx in range(self.__total_hearts)
        ]
        return hearts

    def __new_hearts_background(self) -> PixelImage:
        game_board_background: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=0.75,
            height=.75,
            position=(.5, .5),
        ).set_parent(self.__hearts_container).to_center().create()
        game_board_background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return game_board_background

    def __new_hearts_container(self) -> GridImage:
        width: int = int(self.__parent.width * .1)
        return self.__engine.new_image(
            width=_CAPSULE_WIDTH,
            height=_CAPSULE_HEIGHT,
            image_type=ImageType.GRID_IMAGE,
            row=3,
            col=3,
            total_cols=5,
            total_rows=4,
            path="src/assests/menu/green_menu.png",
            position=(-width, int(self.__parent.height / 2)),
        ).set_parent(self.__parent).center_y().create()


    def update(self, elapsed_time: float) -> None:
        for heart in self.__hearts:
            heart.update(elapsed_time)
        if self.__scattered_heart is not None:
            if self.__scattered_heart_frame_counter >= _SCATTERED_HEART_FRAMES:
                self.__scattered_heart.delete()
                self.__scattered_heart = None
            else:
                self.__scattered_heart.update(elapsed_time)
                self.__scattered_heart_frame_counter += 1
    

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

    def __new_scattered_heart(self) -> FrameImage:
        heart_height: int = int(self.__hearts_background.height / self.__total_hearts)
        position_x: int = int(self.__hearts_background.width / 2)
        return self.__engine.new_image(
                width=1.,
                height=heart_height,
                time_per_frame=.06,
                path="src/assests/frames/scattered_heart.png",
                frames=6,
                image_type=ImageType.FRAME_IMAGE,
                position=(position_x, len(self.__hearts) * heart_height)
            ).set_parent(self.__hearts_background).center_x().create()

    def update_total_hearts(self, total_hearts: int) -> None:
        self.__total_hearts = total_hearts
        for heart in self.__hearts:
            heart.delete()
        self.__hearts = self.__new_hearts()
        for heart in self.__hearts:
            heart.mount()

class _TimeCapsuleComponent:
    def __init__(self, engine: Engine, maze_wrapper: GridImage, capsule_time: float) -> None:
        self.__engine: Engine = engine
        self.__parent: GridImage = maze_wrapper
        self.__time_capsule_container: GridImage = self.__new_time_capsule_container()
        self.__time_capsule_background: PixelImage = self.__new_capsule_time_background()
        self.__capsule_time: float = capsule_time
        self.__sandclock: FrameImage = self.__engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=1.,
            height=.4,
            position=(.5, .5),
            time_per_frame=.1,
            frames=5,
            path="src/assests/frames/sandclock.png"
        ).set_parent(self.__time_capsule_background).to_center().create()
        self.__is_paused: bool = False
        self.__time_passed: float = 0.

    def __new_capsule_time_background(self) -> PixelImage:
        game_board_background: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=.75,
            height=.75,
            position=(.5, .5),
        ).set_parent(self.__time_capsule_container).to_center().create()
        game_board_background.set_background_color(RgbColors.GREEN)
        return game_board_background

    def __new_time_capsule_container(self) -> GridImage:
        x, y = (
            self.__parent.width - int(self.__parent.width * .02),
            int(self.__parent.height / 2)
        )
        return self.__engine.new_image(
            width=_CAPSULE_WIDTH,
            height=_CAPSULE_HEIGHT,
            image_type=ImageType.GRID_IMAGE,
            row=3,
            col=3,
            total_cols=5,
            total_rows=4,
            path="src/assests/menu/green_menu.png",
            position=(x, y)
        ).set_parent(self.__parent).center_y().create()


    def update(self, elapsed_time: float) -> None:
        if self.__time_passed >= self.__capsule_time or self.__is_paused:
            return
        else:
            self.__time_capsule_background.np_put_pixel(
            start_x=0,
            end_x=self.__time_capsule_background.width,
           start_y=0,
           end_y=int(self.__time_passed * self.__time_capsule_background.height / self.__capsule_time),
           color= RgbColors.TRANSPARENT_GREEN
       )

            self.__time_passed += elapsed_time
        self.__sandclock.update(elapsed_time)

    def update_total_time(self, total_time: int) -> None:
        self.__capsule_time =  total_time
        self.__time_capsule_background.set_background_color(RgbColors.GREEN)
        self.__time_passed = 0.

    def start(self) -> None:
        self.__is_paused = False

    def pause(self) -> None:
        self.__is_paused = True



class _ScoreCapsuleComponent:
    def __init__(self, engine: Engine, maze_wrapper: GridImage, total_score: int, score: int=0) -> None:
        self.__engine: Engine = engine
        self.__maze_wrapper: GridImage = maze_wrapper
        self.__total_score: int = total_score
        self.__score: int = score
        self.__score_container: GridImage = self.__new_score_container()
        self.__score_background: PixelImage = self.__new_score_background()
        self.__total_score_part: PixelImage = self.__new_total_score_part()
        self.__score_part: PixelImage = self.__new_score_part()


    def __new_score_part(self) -> PixelImage:
        score_part: PixelImage = self.__engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=int(self.__score_background.width * .5),
                height=1.,
                position=(0., 0.)
        ).set_parent(self.__score_background).create()
        score_part.add_text(
            text=self.__engine.new_text(
                text=str(self.__score),
                color=RgbColors.WHITE,
                font_size=int(score_part.width * .2),
                lettere_spacing=0
            ).to_center(),
            position=(.5, .5)
        )
        return score_part

    def __new_total_score_part(self) -> PixelImage:
        total_score_part: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=.5,
            height=1.,
            position=(.5, .0)
        ).set_parent(self.__score_background).create()
        total_score_part.add_text(
            text=self.__engine.new_text(
                text=f"/{self.__total_score}",
                font_size=int(total_score_part.width * .2),
                lettere_spacing=0,
                color=RgbColors.WHITE
            ).to_center(),
            position=(.5, .5)
        )
        return total_score_part

    def __new_score_container(self) -> GridImage:
        score_container_height: int = int(self.__maze_wrapper.height * .08)
        score_container: GridImage =  self.__engine.new_image(
            width=.4,
            height=.1,
            image_type=ImageType.GRID_IMAGE,
            row=1,
            col=1,
            total_rows=4,
            total_cols=5,
            path="src/assests/menu/green_menu.png",
            position=(int(self.__maze_wrapper.width / 2), -score_container_height)
        ).set_parent(self.__maze_wrapper).center_x().create()
        return score_container

    def __new_score_background(self) -> PixelImage:
        score_background: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=.75,
            height=.75,
            position=(.5, .5),
        ).set_parent(self.__score_container).to_center().create()
        score_background.set_background_color(RgbColors.TRANSPARENT_GREEN)
        return score_background

    def update_score(self, new_score: int) -> None:
        if new_score <= self.__total_score:
            old_score: int = self.__score
            self.__score = new_score
            self.__score_part.update_text(
                text=self.__engine.new_text(
                    color=RgbColors.WHITE,
                    text=f"{self.__score}",
                    font_size=int(self.__score_part.width * .2),
                    lettere_spacing=0
                ).to_center(),
                position=(.5, .5)
            )
            start_x: int = math.floor(old_score * self.__score_background.width / self.__total_score)
            end_x: int = int((new_score - old_score) * self.__score_background.width / self.__total_score) + start_x
            end_y: int = self.__score_background.height
            self.__score_background.np_put_pixel(start_x, end_x, 0, end_y, RgbColors.GREEN)


    def update_total_score(self, total_score: int) -> None:
        self.__total_score = total_score
        self.__total_score_part.update_text(
                text=self.__engine.new_text(
                color=RgbColors.WHITE,
                text=f"{self.__score}",
                font_size=int(self.__score_part.width * .2),
                lettere_spacing=0
            ).to_center(),
            position=(.5, .5)
        )
        self.__score_background.np_put_pixel(
            start_x=0,
            end_x=self.__score_background.width,
            start_y=0,
            end_y=self.__score_background.height,
            color=RgbColors.TRANSPARENT_GREEN
        )
        self.__update_score_background()

    def __update_score_background(self) -> None:
        end_x: int = int(self.__score * self.__score_background.width / self.__total_score)
        end_y: int = self.__score_background.height
        self.__score_background.np_put_pixel(0,  end_x, 0, end_y, RgbColors.GREEN)


class MazeBoard:
    """Manages the maze board's HUD components and game state.

    Coordinates the score, time, and hearts capsules displayed on the
    maze board. Handles pausing and resuming updates, updating game
    statistics, and synchronizing the board with a new game state.
    """

    def __init__(
        self,
        engine: Engine,
        maze: Maze,
        state: MazeBoardState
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
        self.__is_paused: bool = False
        self.__hearts_capsule_component: _HeartsCapsuleComponent = _HeartsCapsuleComponent(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper,
            total_hearts=self.__state.total_hearts
        )
        self.__capsule_time_component: _TimeCapsuleComponent = _TimeCapsuleComponent(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper,
            capsule_time=self.__state.total_time
        )
        self.__score_capsule_component: _ScoreCapsuleComponent = _ScoreCapsuleComponent(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper,
            total_score=self.__state.total_score
        )

    def pause(self) -> None:
        """Pause the maze board's component updates."""
        self.__is_paused = True

    def run(self) -> None:
        """Resume the maze board's component updates."""
        self.__is_paused = False

    def update_total_score(self, new_total_score: int) -> None:
        """Update the maximum available score.

        Args:
            new_total_score: New total score value.
        """
        self.__score_capsule_component.update_total_score(new_total_score)

    def update_score(self, new_score: int) -> None:
        """Update the current score.

        Args:
            new_score: New score value.
        """
        self.__score_capsule_component.update_score(new_score)

    def update(self, elapsed_time: float) -> None:
        """Update board components if the board is not paused.

        Args:
            elapsed_time: Time elapsed since the previous update, in seconds.
        """
        if not self.__is_paused:
            self.__hearts_capsule_component.update(elapsed_time)
            self.__capsule_time_component.update(elapsed_time)
            self.__capsule_time_component.update(elapsed_time)

    def generate_new_hearts(self) -> None:
        """Generate a new set of hearts."""
        self.__hearts_capsule_component.generate_new_hearts()

    def update_state(self, new_state: MazeBoardState) -> None:
        """Replace the current game state and reset HUD components.

        Updates the score, hearts, and time capsules to reflect the
        values provided by the new state.

        Args:
            new_state: New game state to apply to the board.
        """
        self.__state = new_state

        # Reset score
        self.__score_capsule_component.update_total_score(self.__state.total_score)
        self.__score_capsule_component.update_score(0)

        # Reset hearts
        self.__hearts_capsule_component.update_total_hearts(self.__state.total_hearts)

        # Reset time
        self.__capsule_time_component.update_total_time(self.__state.total_time)

    def pop_heart(self) -> None:
        """Remove one heart from the hearts capsule."""
        self.__hearts_capsule_component.pop_heart()

    def start_time(self) -> None:
        """Start the time capsule."""
        self.__capsule_time_component.start()

    def pause_time(self) -> None:
        """Pause the time capsule."""
        self.__capsule_time_component.pause()
