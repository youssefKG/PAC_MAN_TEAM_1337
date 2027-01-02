"""Core game engine built on top of the MLX library.

The module exposes a single shared instance, ``engine``, which owns the
window, the renderer, the event handler and the main game loop. Call it
once to initialize it before using any of its other members.
"""

import sys
from typing import Callable, cast, Literal, overload
from src.core.vector2 import Vector2
from src.core.text import Text, BitMapLoader, BitMapLoaderError
from typing_extensions import Self
from src.mlx.libmlx import (
    set_window_size,
    Renderer,
    RendererType,
    loop,
    loop_hook,
    get_monitor_size,
    get_mouse_position,
    close_window,
)
from src.core.image import (
    ImageFactory,
    ImageType,
    PixelImage,
    GridImage,
    FrameImage,
    PngImage,
    Container,
)
from src.utils import Logger
from src.core.rgb_colors import RgbColors
from src.core.event import EventHandler, EventContainer
from threading import Lock
import time

_DELTA_TIME = 0.0028


class Engine:
    """Manage the window, rendering resources, events and game loop."""

    def __init__(self) -> None:
        """Create an uninitialized engine.

        No window or renderer is created until the instance is called.
        """
        self.__window_width: int
        self.__window_height: int
        self.__renderer: RendererType
        self.__image_factory: ImageFactory
        self.__is_initialized: bool = False
        self.__current_time: float
        self.__event_handler: EventHandler
        self.__lock: Lock = Lock()
        self.__accumulator: float = 0.0
        self.__delta_time: float
        self.__lag: float = 0.0
        self.__elapsed_time: float = 0.0
        self.__bit_map_loader: BitMapLoader

    def __call__(
        self,
        window_width: int | None = None,
        window_height: int | None = None,
        title: str = "Engine",
        monitor_size: bool = False,
        delta_time: float = _DELTA_TIME,
    ) -> Self:
        """Initialize the engine and open the window.

        Calls made after a successful initialization ignore all arguments
        and return the engine unchanged.

        Args:
            window_width: Window width in pixels. Required unless
                ``monitor_size`` is True.
            window_height: Window height in pixels. Required unless
                ``monitor_size`` is True.
            title: Window title, which must be ASCII.
            monitor_size: If True, size the window to the monitor.
            delta_time: Fixed time step between updates, in seconds.

        Returns:
            The engine itself.

        Raises:
            SystemExit: If the size arguments are inconsistent or the
                renderer cannot be created.
        """
        if self.__is_initialized:
            return self
        if monitor_size and (
            window_width is not None or window_height is not None
        ):
            Logger.error(
                "window_width and window_height must not be"
                + " provided when monitor_size is specified.",
                "ENGINE",
            )
            sys.exit(1)
        if not monitor_size and (
            window_width is None or window_height is None
        ):
            print("monitor _size:", monitor_size)
            Logger.error(
                "indow_width and window_height must be provided "
                + "when monitor_size is not specified.",
                "Engine",
            )
            sys.exit(1)
        self.__renderer = Renderer(1, 1, title.encode("ASCII"), True)
        if not self.__renderer:
            Logger.error(
                "Could not initialize the MLX renderer."
                + " Check the graphical display.",
                "ENGINE",
            )
            sys.exit(1)
        if monitor_size:
            self.__window_width, self.__window_height = get_monitor_size()
        else:
            self.__window_width, self.__window_height = cast(
                int, window_width
            ), cast(int, window_height)
        set_window_size(
            self.__renderer, self.__window_width, self.__window_height
        )
        self.__event_handler = EventHandler(self.__renderer, self.__lock)
        self.__image_factory = ImageFactory(self.__renderer)
        try:
            self.__bit_map_loader = BitMapLoader()
        except BitMapLoaderError as error:
            Logger.error(str(error), "ENGINE")
            self.close_window()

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
        position: tuple[int | float, int | float] | None = None,
    ) -> PixelImage: ...

    @overload
    def new_image(
        self,
        /,
        *,
        width: int | float,
        height: int | float,
        image_type: Literal[ImageType.GRID_IMAGE],
        path: str = "",
        col: int = 1,
        row: int = 1,
        total_cols: int = 1,
        total_rows: int = 1,
        position: tuple[int | float, int | float] | None = None,
    ) -> GridImage: ...

    @overload
    def new_image(
        self,
        /,
        *,
        width: int | float,
        height: int | float,
        image_type: Literal[ImageType.PNG_IMAGE],
        path: str = "",
        position: tuple[int | float, int | float] | None = None,
    ) -> PngImage: ...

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
        position: tuple[int | float, int | float] | None = None,
        reverse: bool = False,
    ) -> FrameImage: ...

    @overload
    def new_image(
        self,
        /,
        *,
        width: int | float,
        height: int | float,
        image_type: Literal[ImageType.CONTAINER],
        frames: int = 1,
        path: str = "",
        position: tuple[int | float, int | float] | None = None,
    ) -> Container: ...

    def new_image(
        self,
        /,
        *,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        frames: int = 1,
        path: str = "",
        time_per_frame: float = 0,
        col: int = 1,
        row: int = 1,
        total_cols: int = 1,
        total_rows: int = 1,
        position: tuple[int | float, int | float] | None = None,
        reverse: bool = False,
    ) -> PixelImage | GridImage | FrameImage | PngImage | Container:
        """Create an image of the requested type.

        Args:
            width: Image width.
            height: Image height.
            image_type: Kind of image to create.
            frames: Number of frames.
            path: Path of the source image file.
            time_per_frame: Duration of each animation frame.
            col: Column to use in the grid.
            row: Row to use in the grid.
            total_cols: Number of columns in the grid.
            total_rows: Number of rows in the grid.
            position: Optional ``(x, y)`` position of the image.
            reverse: Whether to reverse the frame animation.

        Returns:
            The new image, whose class matches ``image_type``.
        """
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
            reverse=reverse,
        )

    def new_text(
        self,
        /,
        *,
        text: str,
        font_size: int | float,
        color: RgbColors,
        line_spacing: int = 5,
        lettere_spacing: int = 1,
    ) -> Text:
        """Create a text object drawn with the bitmap font.

        Args:
            text: String to display.
            font_size: Size of the font.
            color: Color of the text.
            line_spacing: Space between lines.
            lettere_spacing: Space between letters.

        Returns:
            The new text object.
        """
        return Text(
            renderer=self.__renderer,
            characteres=self.__bit_map_loader.characteres,
            text=text,
            font_size=font_size,
            lettere_spacing=lettere_spacing,
            color=color,
            line_spacing=line_spacing,
        )

    def set_window_to_monitor_size(self) -> None:
        """Resize the window to the size of the monitor."""
        self.__window_width, self.__window_height = get_monitor_size()
        set_window_size(
            self.__renderer, self.__window_width, self.__window_height
        )

    def game_loop(
        self, *, update: Callable[[], None], render: Callable[[], None]
    ) -> None:
        """Register the frame callbacks and start the main loop.

        Args:
            update: Called once per elapsed fixed time step.
            render: Called once per frame, after the updates.
        """
        loop_hook(
            self.__renderer,
            lambda _: self.__game_loop(update=update, render=render),
        )
        loop(self.__renderer)

    @property
    def lock(self) -> Lock:
        """Lock held while a frame is updated and rendered."""
        return self.__lock

    @property
    def window_dimension(self) -> tuple[int, int]:
        """Window size as ``(width, height)`` in pixels."""
        return self.__window_width, self.__window_height

    def get_mouse_position(self) -> Vector2:
        """Return the current mouse position.

        Returns:
            The mouse coordinates as a vector.
        """
        x, y = get_mouse_position(self.__renderer)
        return Vector2(x=x, y=y)

    def __game_loop(
        self, *, update: Callable[[], None], render: Callable[[], None]
    ) -> None:
        """Process one frame using a fixed time step.

        Args:
            update: Called once per accumulated time step.
            render: Called once after the updates.
        """
        with self.__lock:
            self.__elapsed_time = time.time() - self.__current_time
            self.__lag += self.__elapsed_time
            while self.__lag >= self.__delta_time:
                self.__lag -= self.__delta_time
                update()
            render()
            self.__current_time = time.time()

    def add_events_container(self, event_container: EventContainer) -> None:
        """Register a container of event handlers.

        Args:
            event_container: Container to add to the event handler.
        """
        self.__event_handler.add_container(event_container)

    def close_window(self) -> None:
        """Close the engine window."""
        close_window(self.__renderer)

    @property
    def delta_time(self) -> float:
        """Fixed time step between updates, in seconds."""
        return self.__delta_time

    @property
    def elapsed_time(self) -> float:
        """Seconds measured for the latest frame interval."""
        return self.__elapsed_time


engine: Engine = Engine()

__all__ = ["engine", "Engine"]
