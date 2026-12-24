from configparser import Error as ConfigParserError
from pathlib import Path

import pytest

from model_setup.config.reader import ConfigReader


def test_reports_missing_section(config_fixture: Path, config_file_factory):
    """
    Report a missing configuration section.
    """
    sentinel_hub_and_after = config_fixture.read_text().split(
        "[sentinel_hub]\n", 1
    )[1]
    config_file = config_file_factory(
        f"[sentinel_hub]\n{sentinel_hub_and_after}"
    )

    with pytest.raises(ConfigParserError, match=r"No section: 'topo'"):
        ConfigReader(config_file).path("topo", "file")


def test_reports_missing_option(config_fixture: Path, config_file_factory):
    """
    Report a missing configuration option.
    """
    config_file = config_file_factory(
        config_fixture.read_text().replace("[nlcd]\nfile = nlcd.tif\n", "[nlcd]\n")
    )

    with pytest.raises(
        ConfigParserError, match=r"No option 'file' in section: 'nlcd'"
    ):
        ConfigReader(config_file).path("nlcd", "file")


def test_reports_invalid_integer(config_fixture: Path, config_file_factory):
    """
    Report an invalid integer.
    """
    config_file = config_file_factory(
        config_fixture.read_text().replace("resolution = 80", "resolution = high")
    )

    with pytest.raises(
        ValueError,
        match=r"Invalid 'resolution' in \[sentinel_hub\]: expected an integer",
    ):
        ConfigReader(config_file).integer("sentinel_hub", "resolution")


def test_reports_invalid_date(config_fixture: Path, config_file_factory):
    """
    Report an invalid date.
    """
    config_file = config_file_factory(
        config_fixture.read_text().replace(
            "start_date = 2025-08-17", "start_date = today"
        )
    )

    with pytest.raises(
        ValueError,
        match=r"Invalid 'start_date' in \[sentinel_hub\]: expected YYYY-MM-DD",
    ):
        ConfigReader(config_file).date("sentinel_hub", "start_date")
