from pathlib import Path

from model_setup.config import NlcdConfig
from model_setup.config.reader import ConfigReader


def test_reads_nlcd_config(config_fixture: Path):
    """
    Read configured NLCD source settings.
    """
    config = NlcdConfig.from_reader(ConfigReader(config_fixture))

    assert config is not None
    assert config.file == Path("nlcd.tif")
    assert config.resampling == "mode"


def test_returns_none_without_section(
    config_fixture: Path, config_file_factory
):
    """
    Return no NLCD config when its source section is absent.
    """
    content = config_fixture.read_text().replace(
        "[nlcd]\nfile = nlcd.tif\nresampling = mode\n\n",
        "",
    )

    config = NlcdConfig.from_reader(
        ConfigReader(config_file_factory(content))
    )

    assert config is None
