import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description="ShellStat - Terminal Data Analysis Tool")
    parser.add_argument("--file", type=str, help="Path to data file to pre-load")
    parser.add_argument("--theme", type=str, choices=["dark", "light"], default="dark", help="Color theme")
    args = parser.parse_args()


if __name__ == "__main__":
    main()
