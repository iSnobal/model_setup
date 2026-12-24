from pathlib import Path

from model_setup.config import SentinelHubConfig
from model_setup.config.reader import ConfigReader


def test_reads_sentinel_hub_config(config_fixture: Path):
    """
    Read Sentinel Hub request settings.
    """
    config = SentinelHubConfig.from_reader(ConfigReader(config_fixture))

    assert config is not None
    assert config.time_interval == ("2025-08-17", "2025-11-02")
    assert config.resolution == 80
    assert config.padding_degrees == 0.01
    assert config.max_cloud_cover == 0.25
    assert config.output_dir == Path("lai_data")


def test_returns_none_without_section(
    config_fixture: Path, config_file_factory
):
    """
    Return no Sentinel Hub config when the request section is absent.
    """
    content = config_fixture.read_text().split("[sentinel_hub]\n", 1)
    sentinel_end = content[1].index("[lai]\n")

    config = SentinelHubConfig.from_reader(
        ConfigReader(config_file_factory(content[0] + content[1][sentinel_end:]))
    )

    assert config is None
