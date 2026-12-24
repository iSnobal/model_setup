from configparser import ConfigParser
from datetime import date
from pathlib import Path


class ConfigReader:
    """
    Read typed values from an INI configuration.
    """

    def __init__(self, config_file: Path) -> None:
        """
        Read a configuration file.
        """
        self.parser = ConfigParser()
        self.parser.read(config_file)

    def string(self, section: str, option: str) -> str:
        """
        Read a string from a section.
        """
        return self.parser.get(section, option)

    def date(self, section: str, option: str) -> date:
        """
        Read an ISO date from a section.
        """
        try:
            return date.fromisoformat(self.string(section, option))
        except ValueError as error:
            raise ValueError(
                f"Invalid '{option}' in [{section}]: expected YYYY-MM-DD"
            ) from error

    def integer(self, section: str, option: str) -> int:
        """
        Read an integer from a section.
        """
        try:
            return self.parser.getint(section, option)
        except ValueError as error:
            raise ValueError(
                f"Invalid '{option}' in [{section}]: expected an integer"
            ) from error

    def number(self, section: str, option: str) -> float:
        """
        Read a number from a section.
        """
        try:
            return self.parser.getfloat(section, option)
        except ValueError as error:
            raise ValueError(
                f"Invalid '{option}' in [{section}]: expected a number"
            ) from error

    def path(self, section: str, option: str) -> Path:
        """
        Read a path from a section.
        """
        return Path(self.string(section, option))

    def optional_path(self, section: str, option: str) -> Path | None:
        """
        Read an optional path from a section.
        """
        value = self.parser.get(section, option, fallback=None)

        return Path(value) if value else None

    def has_section(self, section: str) -> bool:
        """
        Return whether a configuration section exists.
        """
        return self.parser.has_section(section)
