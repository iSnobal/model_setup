import argparse
import logging
from configparser import Error as ConfigParserError
from pathlib import Path

from .config import RunConfig
from .pipeline import run


def main() -> None:
    """
    Run from the command-line with configuration file.
    """
    parser = argparse.ArgumentParser(description="Update topo vegetation data.")
    parser.add_argument("config", type=Path, help="Path to the INI config file.")
    arguments = parser.parse_args()

    if not arguments.config.is_file():
        parser.error(f"Configuration file does not exist: {arguments.config}")

    try:
        config = RunConfig.from_file(arguments.config)
    except (ConfigParserError, ValueError) as error:
        parser.error(str(error))

    logging.basicConfig(level=config.logging.level, format="%(message)s")
    run(config)
