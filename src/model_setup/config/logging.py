import logging
from dataclasses import dataclass

from .reader import ConfigReader

VALID_LOG_LEVELS = frozenset(
    {
        "CRITICAL",
        "ERROR",
        "WARNING",
        "INFO",
        "DEBUG",
    }
)


@dataclass(frozen=True)
class LoggingConfig:
    """
    Command-line logging settings.
    """

    level: int

    @classmethod
    def from_reader(
        cls, reader: ConfigReader, section: str = "logging"
    ) -> LoggingConfig:
        """
        Read the logging section or use the default level.
        """
        level = (
            reader.string(section, "level")
            if reader.has_section(section)
            else "INFO"
        )

        if level.upper() not in VALID_LOG_LEVELS:
            raise ValueError(
                f"Invalid 'level' in [{section}]: expected one of "
                f"{', '.join(sorted(VALID_LOG_LEVELS))}"
            )

        return cls(level=getattr(logging, level.upper()))
