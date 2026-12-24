from dataclasses import dataclass
from pathlib import Path

from .lai import LaiConfig
from .logging import LoggingConfig
from .nlcd import NlcdConfig
from .reader import ConfigReader
from .sentinel_hub import SentinelHubConfig
from .vegetation_height import VegetationHeightConfig


@dataclass(frozen=True)
class RunConfig:
    """
    Configuration for one basin setup run.
    """

    topo_file: Path
    vegetation_height: VegetationHeightConfig | None
    nlcd: NlcdConfig | None
    sentinel_hub: SentinelHubConfig | None
    lai: LaiConfig
    qaqc_dir: Path
    logging: LoggingConfig

    @classmethod
    def from_file(cls, config_file: Path) -> RunConfig:
        """
        Load a basin setup configuration from an INI file.

        Parameters
        ----------
        config_file
            Path to the INI file.

        Returns
        -------
        RunConfig
            Parsed run configuration.
        """
        reader = ConfigReader(config_file)
        lai = LaiConfig.from_reader(reader)
        sentinel_hub = SentinelHubConfig.from_reader(reader)

        if lai.file is None and sentinel_hub is None:
            raise ValueError(
                "Missing [sentinel_hub] section when [lai] file is empty"
            )

        return cls(
            topo_file=reader.path("topo", "file"),
            vegetation_height=VegetationHeightConfig.from_reader(reader),
            nlcd=NlcdConfig.from_reader(reader),
            sentinel_hub=sentinel_hub,
            lai=lai,
            qaqc_dir=reader.path("output", "qaqc_dir"),
            logging=LoggingConfig.from_reader(reader),
        )
