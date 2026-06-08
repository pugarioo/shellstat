import argparse
import sys

from app.app import ShellStatApp


def main() -> None:
    parser = argparse.ArgumentParser(description="ShellStat - Terminal Data Analysis Tool")
    parser.add_argument("--file", type=str, help="Path to data file to pre-load")
    parser.add_argument(
        "--theme",
        type=str,
        choices=["dark", "light"],
        default="dark",
        help="Color theme (default: dark)",
    )
    args = parser.parse_args()

    app = ShellStatApp(cli_file=args.file, cli_theme=args.theme)
    try:
        app.run()
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
