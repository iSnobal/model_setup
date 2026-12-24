from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from model_setup.config import RunConfig
from model_setup.pipeline import run
from model_setup.raster import LaiAlignment


def _assert_canopy_call(
    pipeline_mocks: dict,
    vegetation_height: np.ndarray,
    nlcd: np.ndarray,
    max_height: float | None,
) -> None:
    """
    Assert canopy inputs while comparing NumPy arrays safely.
    """
    pipeline_mocks["canopy"].calculate.assert_called_once()
    lai, actual_height, actual_nlcd, actual_max_height = (
        pipeline_mocks["canopy"].calculate.call_args.args
    )
    np.testing.assert_array_equal(
        lai, pipeline_mocks["aligner"].align_lai.return_value.after_fill
    )
    np.testing.assert_array_equal(actual_height, vegetation_height)
    np.testing.assert_array_equal(actual_nlcd, nlcd)
    assert actual_max_height == max_height


@pytest.fixture
def pipeline_mocks_factory(
    run_config: RunConfig,
    canopy_arrays: dict[str, np.ndarray],
    lai_alignment: LaiAlignment,
    tmp_path: Path,
):
    """
    Return a configured mocked pipeline context.
    """

    @contextmanager
    def mock_pipeline(
        config: RunConfig = run_config,
        alignment: LaiAlignment = lai_alignment,
    ):
        with (
            patch("model_setup.pipeline.TopoGrid.from_file") as load_topo,
            patch("model_setup.pipeline.TopoReader") as topo_reader_class,
            patch("model_setup.pipeline.RasterAligner") as aligner_class,
            patch("model_setup.pipeline.SentinelHubClient") as sentinel_class,
            patch("model_setup.pipeline.CanopyParameters") as canopy_class,
            patch("model_setup.pipeline.write_lai_qaqc_plots") as write_lai_qaqc,
            patch("model_setup.pipeline.write_qaqc_plots") as write_qaqc,
            patch("model_setup.pipeline.TopoWriter") as writer_class,
        ):
            topo_grid = MagicMock(height=2, width=2)
            load_topo.return_value = topo_grid

            aligner = aligner_class.return_value
            sentinel = sentinel_class.return_value
            canopy = canopy_class.return_value
            writer = writer_class.return_value
            lai_file = tmp_path / "response.tiff"

            aligner.align_vegetation_height.return_value = canopy_arrays[
                "vegetation_height"
            ]
            aligner.align_nlcd.return_value = canopy_arrays["nlcd"]
            aligner.align_lai.return_value = alignment
            sentinel.download_lai.return_value = lai_file
            canopy.calculate.return_value = (
                canopy_arrays["veg_k"],
                canopy_arrays["veg_tau"],
            )

            yield {
                "topo_grid": topo_grid,
                "load_topo": load_topo,
                "topo_reader": topo_reader_class.return_value,
                "aligner_class": aligner_class,
                "aligner": aligner,
                "sentinel_class": sentinel_class,
                "sentinel": sentinel,
                "canopy_class": canopy_class,
                "canopy": canopy,
                "write_lai_qaqc": write_lai_qaqc,
                "write_qaqc": write_qaqc,
                "writer_class": writer_class,
                "writer": writer,
                "run_config": config,
                "lai_file": lai_file,
                "canopy_arrays": canopy_arrays,
            }

    return mock_pipeline


@pytest.fixture
def pipeline_mocks(pipeline_mocks_factory, run_config: RunConfig) -> dict:
    """
    Run the default mocked pipeline.
    """
    with pipeline_mocks_factory() as mocks:
        run(run_config)
        yield mocks


def test_loads_topo_grid(pipeline_mocks: dict):
    """
    Load the configured topo grid.
    """
    pipeline_mocks["load_topo"].assert_called_once_with(
        pipeline_mocks["run_config"].topo_file
    )


def test_aligns_source_rasters(pipeline_mocks: dict):
    """
    Construct one raster aligner and align all sources.
    """
    pipeline_mocks["aligner_class"].assert_called_once_with(
        topo_grid=pipeline_mocks["topo_grid"],
        lai_config=pipeline_mocks["run_config"].lai,
    )
    pipeline_mocks["aligner"].align_vegetation_height.assert_called_once_with(
        pipeline_mocks["run_config"].vegetation_height.file,
        pipeline_mocks["run_config"].vegetation_height.resampling,
    )
    pipeline_mocks["aligner"].align_nlcd.assert_called_once_with(
        pipeline_mocks["run_config"].nlcd.file,
        pipeline_mocks["run_config"].nlcd.resampling,
    )
    pipeline_mocks["aligner"].align_lai.assert_called_once_with(
        pipeline_mocks["lai_file"]
    )


def test_downloads_sentinel_lai(pipeline_mocks: dict):
    """
    Request Sentinel Hub LAI for the topo grid.
    """
    pipeline_mocks["sentinel_class"].assert_called_once_with(
        pipeline_mocks["run_config"], pipeline_mocks["topo_grid"]
    )
    pipeline_mocks["sentinel"].download_lai.assert_called_once_with()


def test_uses_configured_lai_file(
    run_config: RunConfig,
    tmp_path: Path,
    pipeline_mocks_factory,
):
    """
    Align configured LAI without requesting Sentinel Hub.
    """
    lai_file = tmp_path / "downloaded_lai.tiff"
    config = replace(
        run_config,
        sentinel_hub=None,
        lai=replace(run_config.lai, file=lai_file),
    )

    with pipeline_mocks_factory(config) as mocks:
        run(config)

    mocks["aligner"].align_lai.assert_called_once_with(lai_file)
    mocks["sentinel_class"].assert_not_called()
    mocks["load_topo"].assert_called_once_with(config.topo_file)


def test_writes_lai_qaqc_before_validation(
    run_config: RunConfig,
    lai_alignment: LaiAlignment,
    pipeline_mocks_factory,
):
    """
    Write both LAI maps before rejecting remaining invalid pixels.
    """
    invalid_alignment = LaiAlignment(
        lai_alignment.before_fill,
        np.full_like(lai_alignment.after_fill, np.nan),
        lai_alignment.nodata,
    )

    with (
        pipeline_mocks_factory(alignment=invalid_alignment) as mocks,
        pytest.raises(ValueError, match="no-data or NaN pixels remain"),
    ):
        run(run_config)

    mocks["write_lai_qaqc"].assert_called_once_with(
        run_config.qaqc_dir,
        invalid_alignment.before_fill,
        invalid_alignment.after_fill,
        invalid_alignment.nodata,
    )


def test_calculates_canopy_parameters(pipeline_mocks: dict):
    """
    Calculate canopy parameters from aligned arrays.
    """
    pipeline_mocks["canopy_class"].assert_called_once_with()
    arrays = pipeline_mocks["canopy_arrays"]
    _assert_canopy_call(
        pipeline_mocks,
        arrays["vegetation_height"],
        arrays["nlcd"],
        pipeline_mocks["run_config"].vegetation_height.max_height,
    )


def test_writes_qaqc_plots(pipeline_mocks: dict):
    """
    Write QA/QC plots from aligned and calculated arrays.
    """
    arrays = pipeline_mocks["canopy_arrays"]
    lai_alignment = pipeline_mocks["aligner"].align_lai.return_value
    pipeline_mocks["write_lai_qaqc"].assert_called_once_with(
        pipeline_mocks["run_config"].qaqc_dir,
        lai_alignment.before_fill,
        lai_alignment.after_fill,
        lai_alignment.nodata,
    )
    pipeline_mocks["write_qaqc"].assert_called_once_with(
        pipeline_mocks["run_config"].qaqc_dir,
        arrays["vegetation_height"],
        arrays["nlcd"],
        arrays["veg_k"],
        arrays["veg_tau"],
    )


def test_updates_topo(pipeline_mocks: dict):
    """
    Write aligned inputs and calculated canopy parameters to topo.
    """
    pipeline_mocks["writer_class"].assert_called_once_with(
        pipeline_mocks["run_config"].topo_file, (2, 2)
    )
    arrays = pipeline_mocks["canopy_arrays"]
    pipeline_mocks["writer"].write.assert_called_once_with(
        {
            "veg_height": arrays["vegetation_height"],
            "nlcd": arrays["nlcd"],
            "veg_k": arrays["veg_k"],
            "veg_tau": arrays["veg_tau"],
        }
    )


def test_reads_missing_vegetation_sources_from_topo(
    run_config: RunConfig,
    canopy_arrays: dict[str, np.ndarray],
    pipeline_mocks_factory,
):
    """
    Read vegetation inputs from topo when source sections are absent.
    """
    config = replace(run_config, vegetation_height=None, nlcd=None)

    with pipeline_mocks_factory(config) as mocks:
        topo_reader = mocks["topo_reader"]
        topo_reader.vegetation_height.return_value = canopy_arrays[
            "vegetation_height"
        ]
        topo_reader.nlcd.return_value = canopy_arrays["nlcd"]
        run(config)

    mocks["aligner"].align_vegetation_height.assert_not_called()
    mocks["aligner"].align_nlcd.assert_not_called()
    topo_reader.vegetation_height.assert_called_once_with()
    topo_reader.nlcd.assert_called_once_with()
    _assert_canopy_call(
        mocks,
        canopy_arrays["vegetation_height"],
        canopy_arrays["nlcd"],
        None,
    )
