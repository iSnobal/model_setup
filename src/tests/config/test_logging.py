import logging
from pathlib import Path

import pytest

from model_setup.config import LoggingConfig
from model_setup.config.reader import ConfigReader


def test_reads_logging_level(config_fixture: Path):
    """
    Read the configured log level.
    """
    config = LoggingConfig.from_reader(ConfigReader(config_fixture))

    assert config.level == logging.INFO


def test_defaults_to_info(config_fixture: Path, config_file_factory):
    """
    Use INFO when the logging section is absent.
    """
    content = config_fixture.read_text().replace(
        "[logging]\nlevel = INFO\n",
        "",
    )

    config = LoggingConfig.from_reader(
        ConfigReader(config_file_factory(content))
    )

    assert config.level == logging.INFO


def test_rejects_unknown_level(config_fixture: Path, config_file_factory):
    """
    Report an unsupported log level.
    """
    config_file = config_file_factory(
        config_fixture.read_text().replace("level = INFO", "level = TRACE")
    )

    with pytest.raises(ValueError, match=r"Invalid 'level' in \[logging\]"):
        LoggingConfig.from_reader(ConfigReader(config_file))
