from src.core import Engine, ImageType, PngImage, Vector2, RgbColors
import random

TOTAL_SPIRITS = 30
TOTAL_CLAUDS = 30
CLAUD_STEP = 0.15


class Background:
    def __init__(self, engine: Engine) -> None:
        self._engine: Engine = engine
        self.__window_width: int
        self.__window_height: int
        self.__window_width, self.__window_height = (
            self._engine.window_dimension
        )
        self.__velocity: list[Vector2] = self.__generate_random_velocities(
            TOTAL_SPIRITS
        )
        self.__background_image = (
            self._engine.new_image(
                image_type=ImageType.PNG_IMAGE,
                width=self.__window_width,
                height=self.__window_height,
                position=(0, 0),
                path="src/assests/backgrounds/cenote_light_beam.png",
            )
            .set_parent()
            .create()
        )
        self.__boucing_spirits: list[PngImage] = (
            self.__generate_bouncing_spirits(TOTAL_SPIRITS)
        )
        self.__caluds_steps: list[float] = self.__new_clauds_steps()
        self.__clauds: list[PngImage] = self.__new_clauds()
        self.__black_transparent_background = (
            self._engine.new_image(
                image_type=ImageType.PIXEL_IMAGE,
                width=self.__window_width,
                height=self.__window_height,
                position=(0, 0),
            )
            .set_parent()
            .create()
        )
        self.__black_transparent_background.set_background_color(
            RgbColors.TRANSPARENT_GREEN
        )
        self.__banner: PngImage = (
            self._engine.new_image(
                width=0.2,
                height=0.1,
                image_type=ImageType.PNG_IMAGE,
                path="src/assests/banner.png",
                position=(0.50, 0.0),
            )
            .set_parent(self.__black_transparent_background)
            .center_x()
            .create()
        )
        self.__banner.add_text(
            self._engine.new_text(
                text="PACMAN",
                font_size=int(self.__banner.width * 0.1),
                lettere_spacing=1,
                color=RgbColors.WHITE,
            ).to_center(),
            (0.5, 0.5),
        )

    def __new_clauds_steps(self) -> list[float]:
        steps: list[float] = list()
        for _ in range(TOTAL_CLAUDS):
            steps.append(random.choice([-CLAUD_STEP, CLAUD_STEP]))
        return steps

    def __new_clauds(self) -> list[PngImage]:
        return [
            self._engine.new_image(
                image_type=ImageType.PNG_IMAGE,
                width=int(self.__window_width * 0.2),
                height=int(self.__window_height * 0.15),
                path=random.choice(
                    [
                        "src/assests/Clouds_01.png",
                        "src/assests/Clouds_02.png",
                        "src/assests/Clouds_03.png",
                        "src/assests/Clouds_04.png",
                        "src/assests/Clouds_05.png",
                        "src/assests/Clouds_06.png",
                        "src/assests/Clouds_07.png",
                        "src/assests/Clouds_08.png",
                    ]
                ),
                position=(
                    random.randrange(0, self.__window_width),
                    random.randrange(0, int(self.__window_height)),
                ),
            )
            .set_parent()
            .create()
            for _ in range(TOTAL_CLAUDS)
        ]

    def __generate_random_velocities(self, total: int) -> list[Vector2]:
        return [
            Vector2(
                x=float(
                    random.choice([self.__window_width, -self.__window_width])
                ),
                y=float(
                    random.choice(
                        [self.__window_height, -self.__window_height]
                    )
                ),
            )
            for _ in range(total)
        ]

    def __generate_bouncing_spirits(self, total: int) -> list[PngImage]:
        return [
            (
                self._engine.new_image(
                    image_type=ImageType.PNG_IMAGE,
                    width=20,
                    height=20,
                    path=random.choice(
                        [
                            "src/assests/pacman_static.png",
                            "src/assests/ghost_static.png",
                            "src/assests/blue_ghost_static.png",
                        ]
                    ),
                    position=(
                        random.randrange(0, self.__window_width),
                        random.randrange(0, self.__window_height),
                    ),
                )
                .set_parent()
                .create()
            )
            for _ in range(total)
        ]

    def update(self) -> None:
        for idx, spirit in enumerate(self.__boucing_spirits):
            if spirit.position == self.__velocity[idx]:
                self.__velocity[idx].x = random.randrange(
                    -self.__window_width, self.__window_width
                )
                self.__velocity[idx].y = random.randrange(
                    -self.__window_height, self.__window_height
                )
            if (
                spirit.position.y + spirit.height >= self.__window_height
                or spirit.position.y <= 0
            ):
                self.__velocity[idx].y = -self.__velocity[idx].y
            if (
                spirit.position.x + spirit.width >= self.__window_width
                or spirit.position.x <= 0
            ):
                self.__velocity[idx].x = -self.__velocity[idx].x
            spirit.position.x += self.__velocity[idx].x * 0.00008
            spirit.position.y += self.__velocity[idx].y * 0.00008
        for idx, claud in enumerate(self.__clauds):
            if (
                claud.position.x
                > self.__window_width + self.__window_width * 0.2
            ):
                claud.position.x = -(self.__window_width * 0.2)
                self.__caluds_steps[idx] = CLAUD_STEP
            elif claud.position.x + self.__window_width * 0.2 < 0:
                claud.position.x = (
                    self.__window_width + self.__window_width * 0.2
                )
                self.__caluds_steps[idx] = -CLAUD_STEP
            claud.position.x += self.__caluds_steps[idx]

    def render(self) -> None:
        for spirit in self.__boucing_spirits:
            spirit.render()
        for claud in self.__clauds:
            claud.render()

    def mount(self) -> None:
        self.__background_image.mount()
        for spirit in self.__boucing_spirits:
            spirit.mount()
        for claud in self.__clauds:
            claud.mount()
        self.__black_transparent_background.mount()
        self.__banner.mount()
