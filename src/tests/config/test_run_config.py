import logging
from pathlib import Path

import pytest

from model_setup.config import RunConfig


def test_loads_run_config(config_fixture: Path):
    """
    Load typed values from every configuration section.
    """
    config = RunConfig.from_file(config_fixture)

    assert config.sentinel_hub is not None
    assert config.sentinel_hub.time_interval == ("2025-08-17", "2025-11-02")
    assert config.vegetation_height.resampling == "cubic"
    assert config.vegetation_height.max_vegetation_height == 30.0
    assert config.nlcd.resampling == "mode"
    assert config.lai.fill_search_distance == 2
    assert config.qaqc_dir == Path("qaqc")
    assert config.logging.level == logging.INFO
    assert config.lai.file is None


def test_loads_lai_file(config_fixture: Path, config_file_factory):
    """
    Load an existing LAI file for reuse.
    """
    config_file = config_file_factory(
        config_fixture.read_text().replace(
            "file =\n",
            "file = downloaded_lai.tiff\n",
        )
    )

    config = RunConfig.from_file(config_file)

    assert config.lai.file == Path("downloaded_lai.tiff")


def test_loads_lai_file_without_sentinel_hub(
    config_fixture: Path, config_file_factory
):
    """
    Load local LAI without Sentinel Hub request settings.
    """
    content = config_fixture.read_text()
    content = content.replace("file =\n", "file = downloaded_lai.tiff\n")
    content = content.split("[sentinel_hub]\n", 1)
    sentinel_end = content[1].index("[lai]\n")
    config_file = config_file_factory(content[0] + content[1][sentinel_end:])

    config = RunConfig.from_file(config_file)

    assert config.lai.file == Path("downloaded_lai.tiff")
    assert config.sentinel_hub is None


def test_requires_sentinel_hub_for_download(
    config_fixture: Path, config_file_factory
):
    """
    Require request settings when no local LAI file is configured.
    """
    content = config_fixture.read_text().split("[sentinel_hub]\n", 1)
    sentinel_end = content[1].index("[lai]\n")
    config_file = config_file_factory(content[0] + content[1][sentinel_end:])

    with pytest.raises(
        ValueError,
        match=r"Missing \[sentinel_hub\] section when \[lai\] file is empty",
    ):
        RunConfig.from_file(config_file)


