import logging
import sys


def main() -> None:
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s:%(name)s:%(message)s",
        stream=sys.stderr,
        force=True,
    )

    from src.pacman import Pacman

    pacman: Pacman = Pacman()
    try:
        pacman.run()
    except KeyboardInterrupt:
        pacman.stop()


if __name__ == "__main__":
    main()
