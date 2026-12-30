import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="agent-platform",
        description="Agent Platform operator and developer CLI.",
    )
    parser.add_argument("--version", action="version", version="agent-platform 0.1.0")
    parser.parse_args()
    parser.print_help()


if __name__ == "__main__":
    main()
