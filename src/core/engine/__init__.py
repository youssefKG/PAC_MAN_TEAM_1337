import sys
from typing import Callable, cast, TypeVar, Literal, overload
from src.core.vector2 import Vector2
from src.core.text import Text
from typing_extensions import Self
from src.mlx.libmlx import  (
    set_window_size,
    Renderer,
    RendererType,
    loop,
    loop_hook,
    get_monitor_size,
    get_mouse_position,
    close_window
)
from src.core.image import ImageFactory, ImageType, PixelImage, GridImage, FrameImage, PngImage
from src.utils import Logger
from src.core.rgb_colors import RgbColors
from src.core.event import EventHandler, EventContainer
from threading import Lock
import time

T = TypeVar("T")
 
class Engine:
    def __init__(self) -> None:
        self.__window_width: int
        self.__window_height: int
        self.__renderer: RendererType
        self.__image_factory: ImageFactory
        self.__is_initialized: bool = False
        self.__current_time: float
        self.__event_handler: EventHandler
        self.__lock: Lock = Lock()
        self.__accumulator: float = 0.
        self.__delta_time: float
        self.__lag: float = 0.
        self.__elapsed_time: float = 0.

    def __call__(
        self,
        window_width: int | None=None,
        window_height: int | None=None,
        title: str="Engine",
        monitor_size: bool = False,
        delta_time: float = 0.008
    ) -> Self:
        if self.__is_initialized:
            return self
        if monitor_size and (window_width is not None or window_height is not None):
            Logger.error(
                "window_width and window_height must not be" 
                +" provided when monitor_size is specified.",
                "ENGINE"
            )
            sys.exit(1)
        if not monitor_size and (window_width is None or window_height is None):
            print("monitor _size:" , monitor_size)
            Logger.error(
                "indow_width and window_height must be provided "
                + "when monitor_size is not specified.",
                "Engine"
            )
            sys.exit(1)
        self.__renderer = Renderer(1, 1, title.encode("ASCII"), True)
        if not self.__renderer:
            Logger.error(
                "Could not initialize the MLX renderer. Check the graphical display.",
                "ENGINE"
            )
            sys.exit(1)
        if monitor_size:
            self.__window_width, self.__window_height = get_monitor_size()
        else:
            self.__window_width, self.__window_height = cast(int, window_width), cast(int, window_height)
        set_window_size(self.__renderer, self.__window_width, self.__window_height)
        self.__event_handler = EventHandler(self.__renderer, self.__lock)
        self.__image_factory = ImageFactory(self.__renderer)
        self.__is_initialized = True
        self.__current_time = time.time()
        self.__delta_time = delta_time
        self.__event_handler.receive()
        return self

    @overload
    def new_image(
            self,
            /,
            *,
            width: int | float,
            height: int | float,
            image_type: Literal[ImageType.PIXEL_IMAGE],
            frames: int = 1,
            path: str = "",
            time_per_frame: float = 0,
            col: int = 1,
            row: int = 1,
            total_cols: int = 1,
            total_rows: int = 1,
            position: tuple[int | float, int | float] | None=None,
            is_visible: bool = True,
            reverse: bool = False,
        ) -> PixelImage:
        ...

    @overload
    def new_image(
            self,
            /,
            *,
            width: int | float,
            height: int | float,
            image_type: Literal[ImageType.GRID_IMAGE],
            frames: int = 1,
            path: str = "",
            time_per_frame: float = 0,
            col: int = 1,
            row: int = 1,
            total_cols: int = 1,
            total_rows: int = 1,
            position: tuple[int | float, int | float] | None=None,
            is_visible: bool = True,
            reverse: bool = False
        ) -> GridImage:
        ...

    @overload
    def new_image(
            self,
            /,
            *,
            width: int | float,
            height: int | float,
            image_type: Literal[ImageType.PNG_IMAGE],
            frames: int = 1,
            path: str = "",
            time_per_frame: float = 0,
            col: int = 1,
            row: int = 1,
            total_cols: int = 1,
            total_rows: int = 1,
            position: tuple[int | float, int | float] | None=None,
            is_visible: bool = True,
            reverse: bool = False
        ) -> PngImage:
        ...

    @overload
    def new_image(
            self,
            /,
            *,
            width: int | float,
            height: int | float,
            image_type: Literal[ImageType.FRAME_IMAGE],
            frames: int = 1,
            path: str = "",
            time_per_frame: float = 0,
            col: int = 1,
            row: int = 1,
            total_cols: int = 1,
            total_rows: int = 1,
            position: tuple[int | float, int | float] | None=None,
            is_visible: bool = True,
            reverse: bool=False
        ) -> FrameImage:
        ...

    def new_image(
            self,
            /,
            *,
            width: int | float,
            height: int | float,
            image_type: ImageType=ImageType.PIXEL_IMAGE,
            frames: int = 1,
            path: str = "",
            time_per_frame: float = 0,
            col: int = 1,
            row: int = 1,
            total_cols: int = 1,
            total_rows: int = 1,
            position: tuple[int | float, int | float] | None=None,
            is_visible: bool = True,
            reverse: bool=False
        ) -> PixelImage | GridImage | FrameImage | PngImage:
        return self.__image_factory(
            width=width,
            height=height,
            image_type=image_type,
            frames=frames,
            path=path,
            time_per_frame=time_per_frame,
            total_rows=total_rows,
            total_cols=total_cols,
            col=col,
            row=row,
            position=position,
            is_visible=is_visible,
            reverse=reverse,
        )

    def new_text(
        self, 
        /,
        *,
        text: str,
        font_size: int | float,
        color: RgbColors,
        line_spacing: int=5,
        lettere_spacing: int=1,
     ) -> Text:
        return Text(
                renderer=self.__renderer,
                text=text,
                font_size=font_size,
                lettere_spacing=lettere_spacing,
                color=color,
                line_spacing=line_spacing,
            )

    def set_window_to_monitor_size(self) -> None:
        self.__window_width, self.__window_height = get_monitor_size()
        set_window_size(self.__renderer, self.__window_width, self.__window_height)

    def game_loop(self, *, update: Callable[[], None], render: Callable[[], None]) -> None:
        loop_hook(self.__renderer, lambda _: self.__game_loop(update=update, render=render))
        loop(self.__renderer)


    @property
    def lock(self) -> Lock:
        return self.__lock

    @property
    def window_dimension(self) -> tuple[int, int]:
        return self.__window_width, self.__window_height

    def get_mouse_position(self) -> Vector2:
        x, y = get_mouse_position(self.__renderer)
        return Vector2(x=x, y=y)

    def __game_loop(self, *, update: Callable[[], None], render: Callable[[], None]) -> None:
        with self.__lock:
            self.__elapsed_time = time.time() - self.__current_time
            self.__lag += self.__elapsed_time
            while self.__lag >= self.__delta_time:
                self.__lag -= self.__delta_time
                update()
            render()
            self.__current_time = time.time()

    def add_events_container(self, event_container: EventContainer) -> None:
        self.__event_handler.add_container(event_container)

    def close_window(self) -> None:
        close_window(self.__renderer)

    @property
    def delta_time(self) -> float:
        return self.__delta_time

    @property
    def elapsed_time(self) -> float:
        return self.__elapsed_time

engine: Engine = Engine()
__all__ = ["engine", "Engine"]
