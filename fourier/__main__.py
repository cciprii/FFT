"""Launch the contour experiment with a sample drawing or a user PNG."""

from argparse import ArgumentParser
from pathlib import Path

from .contour import load_contour
from .view import show


def main():
    """Load a single drawing and present image problems as command-line errors."""
    parser = ArgumentParser(description=__doc__)
    default = Path(__file__).resolve().parents[1] / "examples" / "ridge.png"
    parser.add_argument("image", nargs="?", type=Path, default=default, help="input PNG")
    parser.add_argument("--ridge", action="store_true", help="trace a ridge below blue mountains")
    args = parser.parse_args()
    try:
        points = load_contour(args.image, ridge=args.ridge)
    except ValueError as error:
        parser.error(str(error))
    show(points)


if __name__ == "__main__":
    main()
