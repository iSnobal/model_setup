from pathlib import Path

from model_setup.config import VegetationHeightConfig
from model_setup.config.reader import ConfigReader


def test_reads_vegetation_height_config(config_fixture: Path):
    """
    Read configured vegetation-height source settings.
    """
    config = VegetationHeightConfig.from_reader(ConfigReader(config_fixture))

    assert config is not None
    assert config.file == Path("veg_height.tif")
    assert config.resampling == "cubic"
    assert config.max_vegetation_height == 30.0


def test_returns_none_without_section(
    config_fixture: Path, config_file_factory
):
    """
    Return no vegetation config when its source section is absent.
    """
    content = config_fixture.read_text().replace(
        "[vegetation_height]\n"
        "file = veg_height.tif\n"
        "resampling = cubic\n"
        "max_vegetation_height = 30.0\n\n",
        "",
    )

    config = VegetationHeightConfig.from_reader(
        ConfigReader(config_file_factory(content))
    )

    assert config is None
