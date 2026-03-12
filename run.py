#!/usr/bin/env python3

#  TinyPedal is an open-source overlay application for racing simulation.
#  Copyright (C) 2022-2026 TinyPedal developers, see contributors.md file
#
#  This file is part of TinyPedal.
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""
Run program (Modernized for Python 3.14+ and PySide6)
"""

import argparse
import os
import sys

# Direct import of the start function from the main module
from tinypedal.main import start_app


def get_cli_argument() -> argparse.Namespace:
    """Get command line argument"""
    parse = argparse.ArgumentParser(
        description="TinyPedal Modern Launcher",
    )
    parse.add_argument(
        "-l",
        "--log-level",
        choices=range(3),
        default=1,
        type=int,
        help=(
            "set logging output level:"
            " 0 - warning and error only;"
            " 1 - all levels (default);"
            " 2 - output to file;"
        ),
    )
    parse.add_argument(
        "-s",
        "--single-instance",
        choices=range(2),
        default=1,
        type=int,
        help=(
            "set running mode:"
            " 0 - allow running multiple instances;"
            " 1 - single instance (default);"
        ),
    )
    # The --pyside version override argument is removed as PySide6 is now mandatory.
    return parse.parse_args()


if __name__ == "__main__":
    # Ensure working directory is set to script location
    os.chdir(os.path.dirname(os.path.abspath(sys.argv[0])))

    # Load command line arguments
    cli_args = get_cli_argument()

    # Start the application directly, bypassing legacy PySide2 overrides
    start_app(cli_args)