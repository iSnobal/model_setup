from dataclasses import dataclass
from pathlib import Path

from .reader import ConfigReader


@dataclass(frozen=True)
class NlcdConfig:
    """
    NLCD raster source settings.
    """

    file: Path
    resampling: str

    @classmethod
    def from_reader(
        cls, reader: ConfigReader, section: str = "nlcd"
    ) -> NlcdConfig | None:
        """
        Read optional NLCD source settings.
        """
        if not reader.has_section(section):
            return None

        return cls(
            file=reader.path(section, "file"),
            resampling=reader.string(section, "resampling"),
        )
