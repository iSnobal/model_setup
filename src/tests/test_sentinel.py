from unittest.mock import MagicMock, patch

import pytest

from model_setup.config import RunConfig
from model_setup.sentinel import SentinelHubClient
from model_setup.topo import TopoGrid


@pytest.fixture
def sentinel_topo() -> MagicMock:
    """
    Return a topo grid with symmetric WGS84 bounds.
    """
    topo_grid = MagicMock(spec=TopoGrid)
    topo_grid.wgs84_bbox = (-1, -1, 1, 1)

    return topo_grid


@pytest.fixture
def sentinel_config() -> MagicMock:
    """
    Return valid Sentinel Hub OAuth configuration.
    """
    return MagicMock(sh_client_id="client-id", sh_client_secret="client-secret")


def test_uses_request_filename_for_saved_lai(
    run_config: RunConfig,
    sentinel_topo: MagicMock,
    sentinel_config: MagicMock,
):
    """
    Return the exact request-specific TIFF output path.
    """
    request = MagicMock()
    request.get_filename_list.return_value = ["request-hash/response.tiff"]

    with (
        patch("model_setup.sentinel.SHConfig") as sh_config_class,
        patch("model_setup.sentinel.DataCollection"),
        patch("model_setup.sentinel.bbox_to_dimensions", return_value=(10, 10)),
        patch(
            "model_setup.sentinel.SentinelHubRequest", return_value=request
        ) as request_class,
    ):
        sh_config_class.return_value = sentinel_config
        client = SentinelHubClient(run_config, sentinel_topo)
        output_file = client.download_lai()

    assert run_config.sentinel_hub is not None
    assert output_file == run_config.sentinel_hub.output_dir / (
        "request-hash/response.tiff"
    )
    request.save_data.assert_called_once_with(
        raise_download_errors=True, show_progress=False
    )
    request_class.assert_called_once()
    request_bbox = request_class.call_args.kwargs["bbox"]
    assert request_bbox.lower_left == (-1.01, -1.01)
    assert request_bbox.upper_right == (1.01, 1.01)


def test_pads_request_bbox(
    run_config: RunConfig,
    sentinel_topo: MagicMock,
    sentinel_config: MagicMock,
):
    """
    Expand request bounds without changing the topo bounds.
    """
    with patch("model_setup.sentinel.SHConfig", return_value=sentinel_config):
        client = SentinelHubClient(run_config, sentinel_topo)

    bbox = client.padded_bbox()

    assert bbox.lower_left == (-1.01, -1.01)
    assert bbox.upper_right == (1.01, 1.01)
    assert sentinel_topo.wgs84_bbox == (-1, -1, 1, 1)


def test_stops_without_sentinel_hub_credentials(
    run_config: RunConfig, sentinel_topo: MagicMock
):
    """
    Stop before constructing a request without OAuth credentials.
    """
    sh_config = MagicMock(sh_client_id="", sh_client_secret="")

    with (
        patch("model_setup.sentinel.SHConfig", return_value=sh_config),
        patch("model_setup.sentinel.SentinelHubRequest") as request_class,
        pytest.raises(ValueError, match="sh_client_id"),
    ):
        SentinelHubClient(run_config, sentinel_topo)

    request_class.assert_not_called()
