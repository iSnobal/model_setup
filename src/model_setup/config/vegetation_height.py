from dataclasses import dataclass
from pathlib import Path

from .reader import ConfigReader


@dataclass(frozen=True)
class VegetationHeightConfig:
    """
    Vegetation-height raster source settings.
    """

    file: Path
    resampling: str
    max_vegetation_height: float

    @classmethod
    def from_reader(
        cls, reader: ConfigReader, section: str = "vegetation_height"
    ) -> VegetationHeightConfig | None:
        """
        Read optional vegetation-height source settings.
        """
        if not reader.has_section(section):
            return None

        return cls(
            file=reader.path(section, "file"),
            resampling=reader.string(section, "resampling"),
            max_vegetation_height=reader.number(
                section, "max_vegetation_height"
            ),
        )
