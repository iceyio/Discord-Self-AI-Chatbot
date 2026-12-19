#!/usr/bin/env python3
""" Main entry point: opens the setup window, or runs in a terminal with --no-window """
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="Discord Self AI Chatbot")
    parser.add_argument("--no-window", action="store_true",
                        help="run in this terminal with the saved settings (for servers with no screen)")
    parser.add_argument("--check", action="store_true",
                        help="load every module and exit (used by CI to test the built app)")
    args = parser.parse_args()

    if args.check:
        import app.checks, app.headless, bot.client  # noqa: F401
        if not args.no_window:
            import app.window  # noqa: F401
        return 0

    if args.no_window:
        from app.headless import run_headless
        return run_headless()

    from app.window import run_window
    run_window()
    return 0


if __name__ == "__main__":
    sys.exit(main())
