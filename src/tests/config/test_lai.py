from pathlib import Path

from model_setup.config import LaiConfig
from model_setup.config.reader import ConfigReader


def test_reads_lai_config(config_fixture: Path):
    """
    Read LAI source and interpolation settings.
    """
    config = LaiConfig.from_reader(ConfigReader(config_fixture))

    assert config.file is None
    assert config.resampling == "bilinear"
    assert config.fill_search_distance == 2
    assert config.fill_smoothing_iterations == 0


def test_reads_lai_file(config_fixture: Path, config_file_factory):
    """
    Read a configured LAI raster.
    """
    config_file = config_file_factory(
        config_fixture.read_text().replace(
            "file =\n",
            "file = downloaded_lai.tiff\n",
        )
    )

    config = LaiConfig.from_reader(ConfigReader(config_file))

    assert config.file == Path("downloaded_lai.tiff")
