# ============================================================================
# Codam Coding College, Amsterdam 2018-2025, All Rights Reserved.
# See README in the root project for more information.
# ============================================================================
# Python FFI bindings for MLX42
# ============================================================================
# This module provides Python bindings to the MLX42 graphics library using
# the ctypes library. It handles loading the appropriate shared library based
# on the operating system and defines necessary types, constants, and function
# prototypes for interacting with MLX42.
# ============================================================================
"""Python bindings and helper functions for the MLX42 graphics library.

Importing the module loads the MLX42 shared library and declares the C
function signatures. The program exits if the library cannot be loaded.
"""

from typing import Literal

import ctypes
from typing import cast, Callable
from os import path
from logging import critical
from platform import system
import numpy as np

# ============================================================================

try:  # Load FFI Library
    lib = "src/mlx/libmlx42"
    system = system()
    if system == "Linux":
        lib_name = f"{lib}.so"
    elif system == "Darwin":
        lib_name = f"{lib}.dylib"
    elif system == "Windows":
        lib_name = f"{lib}.dll"
    else:
        raise RuntimeError("Unsupported operating system")
    # Check if in the current working directory first
    if path.exists(f"./{lib_name}"):
        mlx = ctypes.CDLL(f"./{lib_name}")
    else:
        mlx = ctypes.CDLL(lib_name)
except OSError as e:
    critical(f"Could not load the MLX42 library '{lib_name}'.")
    critical(e)
    exit(1)

# Type Definitions, Constants, and Enums
# ============================================================================

c_int32 = ctypes.c_int32
c_uint32 = ctypes.c_uint32
c_uint8 = ctypes.c_uint8
c_size_t = ctypes.c_size_t
c_bool = ctypes.c_bool
c_double = ctypes.c_double
c_char_p = ctypes.c_char_p
c_void_p = ctypes.c_void_p

# keys_t
MLX_KEY_SPACE = 32
MLX_KEY_APOSTROPHE = 39
MLX_KEY_COMMA = 44
MLX_KEY_MINUS = 45
MLX_KEY_PERIOD = 46
MLX_KEY_SLASH = 47
MLX_KEY_0 = 48
MLX_KEY_1 = 49
MLX_KEY_2 = 50
MLX_KEY_3 = 51
MLX_KEY_4 = 52
MLX_KEY_5 = 53
MLX_KEY_6 = 54
MLX_KEY_7 = 55
MLX_KEY_8 = 56
MLX_KEY_9 = 57
MLX_KEY_SEMICOLON = 59
MLX_KEY_EQUAL = 61
MLX_KEY_A = 65
MLX_KEY_B = 66
MLX_KEY_C = 67
MLX_KEY_D = 68
MLX_KEY_E = 69
MLX_KEY_F = 70
MLX_KEY_G = 71
MLX_KEY_H = 72
MLX_KEY_I = 73
MLX_KEY_J = 74
MLX_KEY_K = 75
MLX_KEY_L = 76
MLX_KEY_M = 77
MLX_KEY_N = 78
MLX_KEY_O = 79
MLX_KEY_P = 80
MLX_KEY_Q = 81
MLX_KEY_R = 82
MLX_KEY_S = 83
MLX_KEY_T = 84
MLX_KEY_U = 85
MLX_KEY_V = 86
MLX_KEY_W = 87
MLX_KEY_X = 88
MLX_KEY_Y = 89
MLX_KEY_Z = 90
MLX_KEY_LEFT_BRACKET = 91
MLX_KEY_BACKSLASH = 92
MLX_KEY_RIGHT_BRACKET = 93
MLX_KEY_GRAVE_ACCENT = 96
MLX_KEY_ESCAPE = 256
MLX_KEY_ENTER = 257
MLX_KEY_TAB = 258
MLX_KEY_BACKSPACE = 259
MLX_KEY_INSERT = 260
MLX_KEY_DELETE = 261
MLX_KEY_RIGHT = 262
MLX_KEY_LEFT = 263
MLX_KEY_DOWN = 264
MLX_KEY_UP = 265
MLX_KEY_PAGE_UP = 266
MLX_KEY_PAGE_DOWN = 267
MLX_KEY_HOME = 268
MLX_KEY_END = 269
MLX_KEY_CAPS_LOCK = 280
MLX_KEY_SCROLL_LOCK = 281
MLX_KEY_NUM_LOCK = 282
MLX_KEY_PRINT_SCREEN = 283
MLX_KEY_PAUSE = 284
MLX_KEY_F1 = 290
MLX_KEY_F2 = 291
MLX_KEY_F3 = 292
MLX_KEY_F4 = 293
MLX_KEY_F5 = 294
MLX_KEY_F6 = 295
MLX_KEY_F7 = 296
MLX_KEY_F8 = 297
MLX_KEY_F9 = 298
MLX_KEY_F10 = 299
MLX_KEY_F11 = 300
MLX_KEY_F12 = 301
MLX_KEY_F13 = 302
MLX_KEY_F14 = 303
MLX_KEY_F15 = 304
MLX_KEY_F16 = 305
MLX_KEY_F17 = 306
MLX_KEY_F18 = 307
MLX_KEY_F19 = 308
MLX_KEY_F20 = 309
MLX_KEY_F21 = 310
MLX_KEY_F22 = 311
MLX_KEY_F23 = 312
MLX_KEY_F24 = 313
MLX_KEY_F25 = 314
MLX_KEY_KP_0 = 320
MLX_KEY_KP_1 = 321
MLX_KEY_KP_2 = 322
MLX_KEY_KP_3 = 323
MLX_KEY_KP_4 = 324
MLX_KEY_KP_5 = 325
MLX_KEY_KP_6 = 326
MLX_KEY_KP_7 = 327
MLX_KEY_KP_8 = 328
MLX_KEY_KP_9 = 329
MLX_KEY_KP_DECIMAL = 330
MLX_KEY_KP_DIVIDE = 331
MLX_KEY_KP_MULTIPLY = 332
MLX_KEY_KP_SUBTRACT = 333
MLX_KEY_KP_ADD = 334
MLX_KEY_KP_ENTER = 335
MLX_KEY_KP_EQUAL = 336
MLX_KEY_LEFT_SHIFT = 340
MLX_KEY_LEFT_CONTROL = 341
MLX_KEY_LEFT_ALT = 342
MLX_KEY_LEFT_SUPER = 343
MLX_KEY_RIGHT_SHIFT = 344
MLX_KEY_RIGHT_CONTROL = 345
MLX_KEY_RIGHT_ALT = 346
MLX_KEY_RIGHT_SUPER = 347
MLX_KEY_MENU = 348

# cursor_t
MLX_CURSOR_ARROW = 0x00036001
MLX_CURSOR_IBEAM = 0x00036002
MLX_CURSOR_CROSSHAIR = 0x00036003
MLX_CURSOR_HAND = 0x00036004
MLX_CURSOR_HRESIZE = 0x00036005
MLX_CURSOR_VRESIZE = 0x00036006

# mouse_mode_t
MLX_MOUSE_NORMAL = 0x00034001
MLX_MOUSE_HIDDEN = 0x00034002
MLX_MOUSE_DISABLED = 0x00034003

# mouse_key_t
MLX_MOUSE_BUTTON_LEFT = 0
MLX_MOUSE_BUTTON_RIGHT = 1
MLX_MOUSE_BUTTON_MIDDLE = 2

# modifier_key_t
MLX_SHIFT = 0x0001
MLX_CONTROL = 0x0002
MLX_ALT = 0x0004
MLX_SUPERKEY = 0x0008
MLX_CAPSLOCK = 0x0010
MLX_NUMLOCK = 0x0020

MLX_RELEASE = 0
MLX_PRESS = 1
MLX_REPEAT = 2

MLX_STRETCH_IMAGE = 0
# Should images resize with the window as
# it's being resized or not. Default: false
MLX_FULLSCREEN = 1
# Should the window be in Fullscreen, note
# it will fullscreen at the given resolution. Default: false
MLX_MAXIMIZED = 2
# Start the window in a maximized state,
# overwrites the fullscreen state if this is true. Default: false
MLX_DECORATED = 3
# Have the window be decorated witha window bar. Default: true
MLX_HEADLESS = 4
# Run in headless mode, no window is created.
# (NOTE: Still requires some form of window manager such as xvfb)
MLX_SETTINGS_MAX = (5,)  # Setting count.
# Structures
# ============================================================================


class mlx_texture_t(ctypes.Structure):
    """Pixel data of a loaded texture."""

    _fields_ = [
        ("width", c_uint32),
        ("height", c_uint32),
        ("bytes_per_pixel", c_uint8),
        ("pixels", ctypes.POINTER(c_uint8)),
    ]


class mlx_instance_t(ctypes.Structure):
    """One placement of an image in the window."""

    _fields_ = [
        ("x", c_int32),
        ("y", c_int32),
        ("z", c_int32),
        ("enabled", c_bool),
    ]


class xpm_t(ctypes.Structure):
    """Texture loaded from an XPM file."""

    _fields_ = [
        ("texture", mlx_texture_t),
        ("color_count", c_int32),
        ("cpp", c_int32),
        ("mode", ctypes.c_char),
    ]


class mlx_key_data_t(ctypes.Structure):
    """Data passed to a key callback."""

    _fields_ = [
        ("key", c_int32),  # ENUM
        ("action", c_int32),  # ENUM
        ("os_key", c_int32),
        ("modifier", c_int32),  # ENUM
    ]


class mlx_image_t(ctypes.Structure):
    """Image buffer and its instances."""

    _fields_ = [
        ("width", c_uint32),
        ("height", c_uint32),
        ("pixels", ctypes.POINTER(c_uint8)),
        ("instances", ctypes.POINTER(mlx_instance_t)),
        ("count", c_size_t),
        ("enabled", c_bool),
        ("context", c_void_p),
    ]


class mlx_t(ctypes.Structure):
    """Main MLX42 handle for a window."""

    _fields_ = [
        ("window", c_void_p),
        ("context", c_void_p),
        ("width", c_int32),
        ("height", c_int32),
        ("delta_time", c_double),
    ]


# pixels = np.ndarray((w, h), buffer=data, strides=(size_line, 4))
# Function Callbacks
# ============================================================================

mlx_scrollfunc = ctypes.CFUNCTYPE(None, c_double, c_double, c_void_p)
mlx_mousefunc = ctypes.CFUNCTYPE(None, c_int32, c_int32, c_int32, c_void_p)
mlx_cursorfunc = ctypes.CFUNCTYPE(None, c_double, c_double, c_void_p)
mlx_keyfunc = ctypes.CFUNCTYPE(None, mlx_key_data_t, c_void_p)
mlx_resizefunc = ctypes.CFUNCTYPE(None, c_int32, c_int32, c_void_p)
mlx_closefunc = ctypes.CFUNCTYPE(None, c_void_p)
mlx_loop_hook_func = ctypes.CFUNCTYPE(None, c_void_p)

# Function Signatures
# ============================================================================

# Error
mlx.mlx_strerror.argtypes = [c_int32]  # errno_t enum
mlx.mlx_strerror.restype = c_char_p

mlx.mlx_get_errno.argtypes = []
mlx.mlx_get_errno.restype = c_int32  # errno_t enum


# Generic MLj Functions
mlx.mlx_init.argtypes = [c_int32, c_int32, c_char_p, c_bool]
mlx.mlx_init.restype = ctypes.POINTER(mlx_t)

mlx.mlx_set_setting.argtypes = [ctypes.c_int, c_int32]  # mlx_settings_t
mlx.mlx_set_setting.restype = None

mlx.mlx_close_window.argtypes = [ctypes.POINTER(mlx_t)]
mlx.mlx_close_window.restype = None

mlx.mlx_loop.argtypes = [ctypes.POINTER(mlx_t)]
mlx.mlx_loop.restype = None

mlx.mlx_terminate.argtypes = [ctypes.POINTER(mlx_t)]
mlx.mlx_terminate.restype = None

mlx.mlx_get_time.argtypes = []
mlx.mlx_get_time.restype = c_double

mlx.mlx_resize_image.argtypes = [c_void_p, c_uint32, c_uint32]
mlx.mlx_resize_image.restype = ctypes.POINTER(mlx_t)


# Image Functions
mlx.mlx_put_pixel.argtypes = [
    ctypes.POINTER(mlx_image_t),
    c_uint32,
    c_uint32,
    c_uint32,
]
mlx.mlx_put_pixel.restype = None

mlx.mlx_new_image.argtypes = [ctypes.POINTER(mlx_t), c_uint32, c_uint32]
mlx.mlx_new_image.restype = ctypes.POINTER(mlx_image_t)

mlx.mlx_image_to_window.argtypes = [
    ctypes.POINTER(mlx_t),
    ctypes.POINTER(mlx_image_t),
    c_int32,
    c_int32,
]
mlx.mlx_image_to_window.restype = c_int32

mlx.mlx_delete_image.argtypes = [
    ctypes.POINTER(mlx_t),
    ctypes.POINTER(mlx_image_t),
]
mlx.mlx_delete_image.restype = None

# Input
mlx.mlx_is_key_down.argtypes = [ctypes.POINTER(mlx_t), ctypes.c_int]  # keys_t
mlx.mlx_is_key_down.restype = c_bool

# Hooks
mlx.mlx_loop_hook.argtypes = [
    ctypes.POINTER(mlx_t),
    mlx_loop_hook_func,
    c_void_p,
]
mlx.mlx_loop_hook.restype = c_bool

# monitor width
mlx.mlx_get_monitor_size.argtypes = [
    ctypes.c_int32,
    ctypes.POINTER(ctypes.c_int32),
    ctypes.POINTER(ctypes.c_int32),
]
mlx.mlx_get_monitor_size.restype = None

# set window size
mlx.mlx_set_window_size.argtypes = [
    ctypes.POINTER(mlx_t),
    ctypes.c_int32,
    ctypes.c_int32,
]
mlx.mlx_set_window_size.restype = None


# Texture to image
mlx.mlx_texture_to_image.argtypes = [
    ctypes.POINTER(mlx_t),
    ctypes.POINTER(mlx_texture_t),
]
mlx.mlx_texture_to_image.restype = ctypes.POINTER(mlx_image_t)

mlx.mlx_load_png.argtypes = [ctypes.c_char_p]
mlx.mlx_load_png.restype = ctypes.POINTER(mlx_texture_t)
# mouse position
mlx.mlx_get_mouse_pos.argtypes = [
    ctypes.POINTER(mlx_t),
    ctypes.POINTER(ctypes.c_int),
    ctypes.POINTER(ctypes.c_int),
]
mlx.mlx_get_mouse_pos.restype = None


# mlx key hook
mlx.mlx_key_hook.argtypes = [ctypes.POINTER(mlx_t), mlx_keyfunc, c_void_p]
mlx.mlx_key_hook.restype = None


# delete texture

mlx.mlx_delete_texture.argtypes = [ctypes.POINTER(mlx_texture_t)]
mlx.mlx_delete_texture.restype = None

mlx.mlx_set_instance_depth.argtypes = [
    ctypes.POINTER(mlx_instance_t),
    ctypes.c_int32,
]
mlx.mlx_set_instance_depth.restype = None

RendererType = mlx_t
Renderer = mlx.mlx_init

Image = mlx_image_t
hook = ctypes.CFUNCTYPE(None, c_void_p)
loop = mlx.mlx_loop
TextureType = mlx_texture_t

refs: list[object] = []


def put_pixel(image: mlx_image_t, x: int, y: int, color: int) -> None:
    """Set one pixel of an image.

    Args:
        image: Target image.
        x: Horizontal coordinate.
        y: Vertical coordinate.
        color: Color as ``0xRRGGBBAA``.
    """
    mlx.mlx_put_pixel(image, x, y, color)


def delete_texture(texture: mlx_texture_t) -> None:
    """Free a texture.

    Args:
        texture: Texture to free.
    """
    mlx.mlx_delete_texture(texture)


def delete_image(renderer: mlx_t, image: mlx_image_t) -> None:
    """Delete an image and its instances.

    Args:
        renderer: MLX handle that owns the image.
        image: Image to delete.
    """
    mlx.mlx_delete_image(renderer, image)


def get_monitor_size() -> tuple[int, int]:
    """Return the size of the first monitor.

    Returns:
        The ``(width, height)`` in pixels.
    """
    width: ctypes.c_int32 = ctypes.c_int32()
    height: ctypes.c_int32 = ctypes.c_int32()
    monitor_index: ctypes.c_int32 = ctypes.c_int32(0)
    mlx.mlx_get_monitor_size(
        monitor_index, ctypes.byref(width), ctypes.byref(height)
    )
    return width.value, height.value


def image_to_window(
    mlx_ptr: mlx_t, image: mlx_image_t, x: int, y: int
) -> None:
    """Add an instance of an image to the window.

    Args:
        mlx_ptr: MLX handle of the window.
        image: Image to place.
        x: Horizontal position in the window.
        y: Vertical position in the window.
    """
    mlx.mlx_image_to_window(mlx_ptr, image, x, y)


def new_image(mlx_ptr: mlx_t, width: int, height: int) -> mlx_image_t:
    """Create a blank image.

    Args:
        mlx_ptr: MLX handle that will own the image.
        width: Width in pixels.
        height: Height in pixels.

    Returns:
        The new image.
    """
    image = cast(mlx_image_t, mlx.mlx_new_image(mlx_ptr, width, height))
    return image


def set_window_size(renderer: mlx_t, width: int, height: int) -> None:
    """Resize the window.

    Args:
        renderer: MLX handle of the window.
        width: New width in pixels.
        height: New height in pixels.
    """
    mlx.mlx_set_window_size(renderer, width, height)


def loop_hook(
    renderer: RendererType,
    function: Callable[[object], None],
) -> None:
    """Register a function to run on every frame.

    Args:
        renderer: MLX handle of the window.
        function: Callback receiving the user parameter.
    """
    callback = hook(function)
    refs.append(callback)
    mlx.mlx_loop_hook(
        renderer,
        callback,
        None,
    )


def close_window(renderer: mlx_t) -> None:
    """Request the window to close.

    Args:
        renderer: MLX handle of the window.
    """
    mlx.mlx_close_window(renderer)


def key_hook(renderer: RendererType, function: Callable[[int], None]) -> None:
    """Register a function to run on key events.

    Args:
        renderer: MLX handle of the window.
        function: Callback receiving the key code.
    """
    def my_hook(mlx_key_data: mlx_key_data_t, _: object) -> None:
        """Pass the key code of an event to the callback."""
        function(mlx_key_data.key)

    callback = mlx_keyfunc(my_hook)
    refs.append(callback)
    mlx.mlx_key_hook(renderer, callback, None)


def load_texture(path: str) -> TextureType:
    """Load a PNG file as a texture.

    Args:
        path: ASCII path of the PNG file.

    Returns:
        A pointer to the texture, which is null if loading failed.
    """
    return cast(
        TextureType,
        cast(
            object,
            mlx.mlx_load_png(path.encode("ASCII")),
        ),
    )


def texture_to_image(mlx_ptr: mlx_t, texture: mlx_texture_t) -> mlx_image_t:
    """Create an image from a texture.

    Args:
        mlx_ptr: MLX handle that will own the image.
        texture: Source texture.

    Returns:
        The new image.
    """
    return cast(mlx_image_t, mlx.mlx_texture_to_image(mlx_ptr, texture))


def resize_image(image: mlx_image_t, width: int, height: int) -> None:
    """Resize an image in place.

    Args:
        image: Image to resize.
        width: New width in pixels.
        height: New height in pixels.
    """
    _ = mlx.mlx_resize_image(image, width, height)


def load_png_image(
    *, renderer: RendererType, path: str, width: int, height: int
) -> mlx_image_t:
    """Load a PNG file as an image of the given size.

    Args:
        renderer: MLX handle that will own the image.
        path: ASCII path of the PNG file.
        width: Image width in pixels.
        height: Image height in pixels.

    Returns:
        The loaded image.
    """
    texture: mlx_texture_t = load_texture(path)
    image_texture: mlx_image_t = texture_to_image(renderer, texture)
    delete_texture(texture)
    resize_image(image_texture, width, height)
    return image_texture


def get_image_view(image: mlx_image_t, width: int, height: int) -> memoryview:
    """Give direct access to the pixel bytes of an image.

    Args:
        image: Source image.
        width: Image width in pixels.
        height: Image height in pixels.

    Returns:
        A writable view of ``width * height * 4`` bytes.
    """
    data_arr = ctypes.c_char * (width * height * 4)
    data_view = memoryview(
        data_arr.from_address(ctypes.addressof(image.contents.pixels.contents))
    ).cast("B")
    return data_view


def set_background_color(image: mlx_image_t, color: int) -> None:
    """Fill a whole image with one color.

    Args:
        image: Target image.
        color: Raw pixel value, ``0xAABBGGRR`` on little-endian machines.
    """
    image_width: int = int(image.contents.width)
    image_height: int = int(image.contents.height)
    pixels = np.ndarray(
        shape=(image_height, image_width),
        buffer=get_image_view(image, image_width, image_height),
        dtype=np.uint32,
    )
    pixels[:] = color


def get_image_from_grid_texture(
    *,
    renderer: mlx_t,
    path: str,
    col: int,
    row: int,
    total_cols: int,
    total_rows: int,
    width: int,
    height: int,
) -> mlx_image_t:
    """Create an image from one cell of a grid texture.

    Args:
        renderer: MLX handle that will own the image.
        path: ASCII path of the PNG file.
        col: Zero-based column of the cell.
        row: Zero-based row of the cell.
        total_cols: Number of columns in the grid.
        total_rows: Number of rows in the grid.
        width: Final image width in pixels.
        height: Final image height in pixels.

    Returns:
        The cell as a resized image.
    """
    texture: TextureType = load_texture(path)
    texture_width: int = cast(int, texture.contents.width)
    texture_height: int = cast(int, texture.contents.height)
    image_width: int = texture_width // total_cols
    image_height: int = texture_height // total_rows
    image: mlx_image_t = new_image(renderer, image_width, image_height)
    texture_image: mlx_image_t = texture_to_image(renderer, texture)
    start_x: int = col * image_width
    start_y: int = row * image_height
    texture_image_pixels = np.ndarray(
        shape=(texture_height, texture_width),
        buffer=get_image_view(texture_image, texture_width, texture_height),
        dtype=np.uint32,
    )
    new_image_pixels = np.ndarray(
        shape=(image_height, image_width),
        buffer=get_image_view(image, image_width, image_height),
        dtype=np.uint32,
    )
    new_image_pixels[:] = texture_image_pixels[
        start_y:start_y + image_height, start_x:start_x + image_width
    ]
    resize_image(image, width, height)
    delete_image(renderer, texture_image)
    delete_texture(texture)
    return image


def image_from_bit_map(
    renderer: mlx_t,
    bit_map: list[list[Literal[0, 1]]],
    width: int,
    height: int,
    color: int,
) -> mlx_image_t:
    """Create an image from a grid of 0 and 1 values.

    Args:
        renderer: MLX handle that will own the image.
        bit_map: Rows of pixels. Cells equal to 1 are colored.
        width: Final image width in pixels.
        height: Final image height in pixels.
        color: Raw pixel value, ``0xAABBGGRR`` on little-endian machines.

    Returns:
        The resized image.
    """
    total_rows: int = len(bit_map)
    total_cols: int = len(bit_map[0])
    image: mlx_image_t = new_image(renderer, total_cols, total_rows)
    image_view = get_image_view(image, total_cols, total_rows)
    pixels = np.ndarray(
        shape=(total_rows, total_cols), buffer=image_view, dtype=np.uint32
    )
    for y, row in enumerate(bit_map):
        for x, col in enumerate(row):
            if col == 1:
                pixels[y, x] = color
    resize_image(image, width, height)
    return image


def get_frames_of_images(
    *,
    renderer: RendererType,
    path: str,
    width: int,
    height: int,
    frames: int = 1,
) -> list[mlx_image_t]:
    """Split a horizontal sprite sheet into separate images.

    Args:
        renderer: MLX handle that will own the images.
        path: ASCII path of the PNG file.
        width: Width of each resulting image in pixels.
        height: Height of each resulting image in pixels.
        frames: Number of frames in the sheet.

    Returns:
        The frames, from left to right.
    """
    images: list[mlx_image_t] = []
    texture: TextureType = load_texture(path)
    texture_image: Image = texture_to_image(renderer, texture)
    texture_width: int = cast(int, cast(object, texture_image.contents.width))
    image_height: int = cast(int, cast(object, texture_image.contents.height))
    image_width: int = texture_width // frames
    texture_image_pixels = np.ndarray(
        shape=(image_height, texture_width),
        buffer=get_image_view(texture_image, texture_width, image_height),
        dtype=np.uint32,
    )
    for frame_idx in range(frames):
        start_x: int = frame_idx * image_width
        image: mlx_image_t = new_image(
            renderer,
            image_width,
            image_height,
        )
        image_pixels = np.ndarray(
            shape=(image_height, image_width),
            buffer=get_image_view(image, image_height, image_width),
            dtype=np.uint32,
        )
        image_pixels[:] = texture_image_pixels[
            0:image_height, start_x:start_x + image_width
        ]
        resize_image(image, width, height)
        images.append(image)
    delete_texture(texture)
    delete_image(renderer, texture_image)
    return images


def get_mouse_position(mlx_ptr: mlx_t) -> tuple[int, int]:
    """Return the mouse position.

    Args:
        mlx_ptr: MLX handle of the window.

    Returns:
        The ``(x, y)`` coordinates.
    """
    width: ctypes.c_int = ctypes.c_int()
    height: ctypes.c_int = ctypes.c_int()
    mlx.mlx_get_mouse_pos(mlx_ptr, ctypes.byref(width), ctypes.byref(height))
    return width.value, height.value


def toggle_image(image: mlx_image_t) -> None:
    """Switch an image between shown and hidden.

    Args:
        image: Target image.
    """
    image.contents.enabled = not image.contents.enabled


def hide_image(image: mlx_image_t) -> None:
    """Hide an image.

    Args:
        image: Target image.
    """
    image.contents.enabled = False


def display_image(image: mlx_image_t) -> None:
    """Show an image.

    Args:
        image: Target image.
    """
    image.contents.enabled = True


def is_key_pressed(renderer: mlx_t, key: int) -> bool:
    """Check whether a key is currently held down.

    Args:
        renderer: MLX handle of the window.
        key: Key code.

    Returns:
        True if the key is down.
    """
    return cast(bool, cast(object, mlx.mlx_is_key_down(renderer, key)))


def np_put_pixel(
    image: mlx_image_t,
    width: int,
    height: int,
    start_x: int,
    end_x: int,
    start_y: int,
    end_y: int,
    color: int,
) -> None:
    """Fill a rectangle of an image with one color.

    Args:
        image: Target image.
        width: Image width in pixels.
        height: Image height in pixels.
        start_x: First column, included.
        end_x: Last column, excluded.
        start_y: First row, included.
        end_y: Last row, excluded.
        color: Raw pixel value, ``0xAABBGGRR`` on little-endian machines.
    """
    image_view = get_image_view(image, width, height)
    image_pixels = np.ndarray(
        shape=(height, width), buffer=image_view, dtype=np.int32
    )
    image_pixels[start_y:end_y, start_x:end_x] = ctypes.c_int32(color)


def set_instance_depth(instance: mlx_instance_t, z_index: int) -> None:
    """Set the drawing depth of an image instance.

    Args:
        instance: Instance to change.
        z_index: New depth.
    """
    mlx.mlx_set_instance_depth(ctypes.byref(instance), z_index)
