"""Animated image made of a sequence of frames."""

from typing import override, final
from typing_extensions import Self
from src.mlx.libmlx import (
    Image,
    RendererType,
    get_frames_of_images,
    image_to_window,
    hide_image,
    display_image,
    delete_image,
)
import time
from .base import BaseImage, ImageType


@final
class FrameImage(BaseImage):
    """Image that cycles through frames at a fixed interval."""

    def __init__(
        self,
        /,
        *,
        renderer: RendererType,
        width: int | float,
        height: int | float,
        image_type: ImageType,
        path: str,
        time_per_frame: float,
        position: tuple[int | float, int | float] | None,
        frames: int = 1,
        reverse: bool = False,
    ) -> None:
        """Store the animation settings.

        The frames are loaded later, by ``create``.

        Args:
            renderer: MLX renderer that draws the frames.
            width: Width in pixels, or as a fraction of the parent.
            height: Height in pixels, or as a fraction of the parent.
            image_type: Kind of image.
            path: Path of the source image file.
            time_per_frame: Duration of each frame, in seconds.
            position: ``(x, y)`` position, or None.
            frames: Number of frames in the animation.
            reverse: If True, play the frames in reverse order.
        """
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
        )
        self._path: str = path
        self.__total_frames: int = frames
        self.__frames_image: list[Image]
        self.__start_time: float = time.time()
        self.__last_update: float = 0.0
        self.__current_frame_idx: int = 0
        self.__time_per_frame: float = time_per_frame
        self.__has_been_on_screen: bool = False
        self.__reverse: bool = reverse

    @override
    def create(self) -> Self:
        """Load the frames and add them, hidden, to the window.

        Returns:
            The image itself.
        """
        self.__frames_image = get_frames_of_images(
            renderer=self._renderer,
            path=self._path,
            frames=self.__total_frames,
            width=self._width,
            height=self._height,
        )
        if self.__reverse:
            self.__frames_image.reverse()
        for frame_image in self.__frames_image:
            hide_image(frame_image)
            image_to_window(
                self._renderer,
                frame_image,
                int(self._position.y),
                int(self._position.x),
            )
        return self

    @override
    def mount(self) -> None:
        """Reset the animation.

        All frames stay hidden until the next call to ``render``.
        """
        self.__current_frame_idx = 0
        self.__start_time = time.time()
        self.__last_update = self.__start_time + self.__time_per_frame
        for frame_image in self.__frames_image:
            hide_image(frame_image)

    @override
    def unmount(self) -> None:
        """Hide all frames."""
        for image in self.__frames_image:
            hide_image(image)

    @property
    def __get_current_image(self) -> Image:
        """Frame at the current animation index."""
        return self.__frames_image[self.__current_frame_idx]

    @override
    def render(self) -> None:
        """Advance the animation if due and update the frame position."""
        current_time: float = time.time()
        elapsed_time: float = current_time - self.__start_time
        self.__start_time = current_time
        if self.__last_update >= self.__time_per_frame:
            hide_image(self.__frames_image[self.__current_frame_idx])
            display_image(
                self.__frames_image[
                    (self.__current_frame_idx + 1) % self.__total_frames
                ]
            )
            self.__current_frame_idx = (
                self.__current_frame_idx + 1
            ) % self.__total_frames
            self.__last_update = 0.0
        self.__last_update += elapsed_time
        self.__frames_image[self.__current_frame_idx].contents.instances[
            0
        ].x = int(self._position.x)
        self.__frames_image[self.__current_frame_idx].contents.instances[
            0
        ].y = int(self._position.y)

    @override
    def delete(self) -> None:
        """Delete all frames and detach the image from its parent."""
        if self._parent is not None:
            self._parent.delete_children(self.id)
        for frame_img in self.__frames_image:
            hide_image(frame_img)
            delete_image(self._renderer, frame_img)
