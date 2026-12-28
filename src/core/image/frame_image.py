from typing import override, final
from typing_extensions import Self
from src.mlx.libmlx import (
    Image,
    RendererType,
    get_frames_of_images,
    image_to_window,
    hide_image,
    display_image,
    delete_image
)
import time
from .base import BaseImage, ImageType

@final
class FrameImage(BaseImage):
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
        frames:  int = 1,
        is_visible: bool,
        reverse: bool=False
    ) -> None:
        super().__init__(
            renderer=renderer,
            width=width,
            height=height,
            image_type=image_type,
            position=position,
            is_visible=is_visible
        )
        self._path: str = path
        self.__total_frames: int = frames
        self.__frames_image: list[Image]
        self.__start_time: float = time.time()
        self.__last_update: float = 0.
        self.__current_frame_idx: int = 0
        self.__time_per_frame: float = time_per_frame
        self.__has_been_on_screen: bool = False
        self.__reverse: bool = reverse


    @override
    def create(self) -> Self:
        self.__frames_image = get_frames_of_images(
            renderer=self._renderer,
            path=self._path,
            frames=self.__total_frames,
            width=self._width,
            height=self._height
        )
        if self.__reverse:
            self.__frames_image.reverse()
        return self

    @override
    def mount(self) -> None:
        self.__current_frame_idx = 0
        self.__start_time = time.time()
        self.__last_update = self.__start_time + self.__time_per_frame
        if not self.__has_been_on_screen:
            for frame_image in self.__frames_image:
                hide_image(frame_image)
                image_to_window(
                    self._renderer,
                    frame_image,
                    int(self._position.y),
                    int(self._position.x)
                )
                self.__has_been_on_screen = True

    @override
    def unmount(self) -> None:
        hide_image(self.__frames_image[self.__current_frame_idx])

    @override
    def hide_all(self) -> None:
        self._is_visible = False
        hide_image(self.__frames_image[self.__current_frame_idx])

    @override
    def hide(self) -> None:
        self._is_visible = False
        hide_image(self.__frames_image[self.__current_frame_idx])

    @override
    def display_all(self) -> None:
        display_image(self.__frames_image[self.__current_frame_idx])
        self.__current_frame_idx = 0
        self.__last_update = self.__time_per_frame
        self._is_visible = True

    @override
    def display(self) -> None:
        display_image(self.__frames_image[self.__current_frame_idx])
        self.__current_frame_idx = 0
        self.__last_update = self.__time_per_frame
        self._is_visible = True

    @property
    def __get_current_image(self) -> Image:
        return self.__frames_image[self.__current_frame_idx]

    @override
    def render(self) -> None:
        current_time: float = time.time()
        elapsed_time: float = current_time - self.__start_time
        self.__start_time = current_time
        if self._is_visible:
            if self.__last_update >= self.__time_per_frame:
                hide_image(self.__frames_image[self.__current_frame_idx])
                display_image(self.__frames_image[(self.__current_frame_idx + 1) % self.__total_frames])
                self.__current_frame_idx = (self.__current_frame_idx + 1) % self.__total_frames
                self.__last_update = 0.
            self.__last_update += elapsed_time
            self.__frames_image[self.__current_frame_idx].contents.instances[0].x = int(self._position.x)
            self.__frames_image[self.__current_frame_idx].contents.instances[0].y = int(self._position.y)

    @override
    def delete(self) -> None:
        if self._parent is not None:
            self._parent.delete_children(self.id)
        for frame_img in self.__frames_image:
            hide_image(frame_img)
            delete_image(self._renderer, frame_img)
