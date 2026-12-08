from src.core import FrameImage, PixelImage, GridImage, Engine, ImageType, RgbColors

_CAPSULE_WIDTH = 0.1
_CAPSULE_HEIGHT = .4

class HeartsCapsuleComponent:
    def __init__(self, engine: Engine, maze_wrapper: GridImage) -> None:
        self.__engine: Engine = engine
        self.__parent: GridImage = maze_wrapper
        self.__hearts_container: GridImage = self.__new_hearts_container()
        self.__hearts_background: PixelImage = self.__new_hearts_background()
        self.__hearts: list[FrameImage] = self.__new_hearts()
        self.__scatered_heart: FrameImage = self
        self.__scatered_heart_frame_counter: int = 0

    def __new_hearts(self) -> list[FrameImage]:
        hearts: list[FrameImage] = [
            self.__engine.new_image(
                width=1.,
                height=.2,
                time_per_frame=.2,
                path="src/assests/frames/heart.png",
                frames=5,
                image_type=ImageType.FRAME_IMAGE,
                position=(.5, idx * .2)
            )
            .set_parent(self.__hearts_background)
            .center_x()
            .create() for idx in range(5)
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
    
    def pop_heart(self) -> None:
        poped_heart: FrameImage = self.__hearts.pop()
        poped_heart.delete()

    def __new_scatered_heart(self) -> FrameImage:
        return self.__engine.new_image(
                image_type=ImageType.FRAME_IMAGE,
                width=1.,
                height=0.2 * len(self.__hearts)
                time_per_frame=.2,
            )


class TimeCapsuleComponent:
    def __init__(self, engine: Engine, maze_wrapper: GridImage, capsule_time: float) -> None:
        self.__engine: Engine = engine
        self.__parent: GridImage = maze_wrapper
        self.__hearts_container: GridImage = self.__new_time_container()
        self.__hearts_background: PixelImage = self.__new_time_background()
        self.__capsule_time: float = capsule_time
        self.__sandclock: FrameImage = self.__engine.new_image(
            image_type=ImageType.FRAME_IMAGE,
            width=1.,
            height=.4,
            position=(.5, .5),
            time_per_frame=.1,
            frames=5,
            path="src/assests/frames/sandclock.png"
        ).set_parent(self.__hearts_background).to_center().create()
        self.__is_paused: bool = False

    def __new_time_background(self) -> PixelImage:
        game_board_background: PixelImage = self.__engine.new_image(
            image_type=ImageType.PIXEL_IMAGE,
            width=.75,
            height=.75,
            position=(.5, .5),
        ).set_parent(self.__hearts_container).to_center().create()
        game_board_background.set_background_color(RgbColors.GREEN)
        return game_board_background

    def __new_time_container(self) -> GridImage:
        return self.__engine.new_image(
            width=_CAPSULE_WIDTH,
            height=_CAPSULE_HEIGHT,
            image_type=ImageType.GRID_IMAGE,
            row=3,
            col=3,
            total_cols=5,
            total_rows=4,
            path="src/assests/menu/green_menu.png",
            position=(self.__parent.width - int(self.__parent.width * .02), int(self.__parent.height / 2)),
        ).set_parent(self.__parent).center_y().create()


    def update(self, elapsed_time: float) -> None:
        self.__sandclock.update(elapsed_time)



class ScoreCapsuleComponent:
    def __init__(self, engine: Engine, maze_wrapper: GridImage) -> None:
        self.__engine: Engine = engine
        self.__maze_wrapper: GridImage = maze_wrapper
        self.__score_container: GridImage = self.__new_score_container()
        self.__score_background: PixelImage = self.__new_score_background()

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

class MazeBoard:
    def __init__(
        self,
        engine: Engine,
        maze_wrapper: GridImage,
        capsule_time: float,
        total_pacgums: int,
        score_per_pacgum: int
     ) -> None:
        self.__engine: Engine = engine
        self.__maze_wrapper: GridImage = maze_wrapper
        self.__capsult_time: float = capsule_time
        self.__hearts: HeartsCapsuleComponent = HeartsCapsuleComponent(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper
        )
        self.__capsule_time: float = capsule_time
        self.__capsule_time_component: TimeCapsuleComponent = TimeCapsuleComponent(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper,
            capsule_time=self.__capsule_time
        )
        self.__score_capsule_components: ScoreCapsuleComponent = ScoreCapsuleComponent(
            engine=self.__engine,
            maze_wrapper=self.__maze_wrapper
        )
        self.__total_pacgums: int = total_pacgums
        self.__score_per_pacgum: int = score_per_pacgum
        self.__is_paused: bool = False

    def pause(self) -> None:
        self.__is_paused = True

    def run(self) -> None:
        self.__is_paused = False

    def update(self, elapsed_time: float) -> None:
        if not self.__is_paused:
            self.__hearts.update(elapsed_time)
            self.__capsule_time_component.update(elapsed_time)


    def pop_heart(self) -> None:
        pass
