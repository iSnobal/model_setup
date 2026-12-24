from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .reader import ConfigReader


@dataclass(frozen=True)
class SentinelHubConfig:
    """
    Sentinel Hub LAI request settings.
    """

    start_date: date
    end_date: date
    resolution: int
    padding_degrees: float
    max_cloud_cover: float
    output_dir: Path

    @classmethod
    def from_reader(
        cls, reader: ConfigReader, section: str = "sentinel_hub"
    ) -> SentinelHubConfig | None:
        """
        Read optional Sentinel Hub request settings.
        """
        if not reader.has_section(section):
            return None

        return cls(
            start_date=reader.date(section, "start_date"),
            end_date=reader.date(section, "end_date"),
            resolution=reader.integer(section, "resolution"),
            padding_degrees=reader.number(section, "padding_degrees"),
            max_cloud_cover=reader.number(section, "max_cloud_cover"),
            output_dir=reader.path(section, "output_dir"),
        )

    @property
    def time_interval(self) -> tuple[str, str]:
        """
        Sentinel Hub time interval in ISO date format.
        """
        return self.start_date.isoformat(), self.end_date.isoformat()
