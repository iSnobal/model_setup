from dataclasses import dataclass
from pathlib import Path

from .reader import ConfigReader


@dataclass(frozen=True)
class LaiConfig:
    """
    LAI raster alignment settings.
    """

    file: Path | None
    resampling: str
    fill_search_distance: int
    fill_smoothing_iterations: int

    @classmethod
    def from_reader(
        cls, reader: ConfigReader, section: str = "lai"
    ) -> LaiConfig:
        """
        Read LAI raster alignment settings.
        """
        return cls(
            file=reader.optional_path(section, "file"),
            resampling=reader.string(section, "resampling"),
            fill_search_distance=reader.integer(
                section, "fill_search_distance"
            ),
            fill_smoothing_iterations=reader.integer(
                section, "fill_smoothing_iterations"
            ),
        )
