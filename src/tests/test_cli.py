import sys
from pathlib import Path

import pytest

from model_setup.cli import main


def test_reports_config_error_without_traceback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
):
    """
    Exit with a concise CLI error for invalid configuration.
    """
    config_file = tmp_path / "missing.ini"
    monkeypatch.setattr(sys, "argv", ["model-setup", str(config_file)])

    with pytest.raises(SystemExit, match="2"):
        main()

    error = capsys.readouterr().err
    assert f"Configuration file does not exist: {config_file}" in error
    assert "Traceback" not in error
