import logging
from datetime import date
from pathlib import Path

import numpy as np
import pytest
from osgeo import osr

from model_setup.config import (
    LaiConfig,
    LoggingConfig,
    NlcdConfig,
    RunConfig,
    SentinelHubConfig,
    VegetationHeightConfig,
)
from model_setup.raster import LaiAlignment
from model_setup.topo import TopoGrid


@pytest.fixture
def config_fixture() -> Path:
    """
    Return the shared model setup configuration fixture.
    """
    return Path(__file__).parent / "fixtures" / "model_setup.ini"


@pytest.fixture
def config_file_factory(tmp_path: Path):
    """
    Write one model setup configuration and return its path.
    """

    def write(content: str) -> Path:
        config_file = tmp_path / "model_setup.ini"
        config_file.write_text(content)
        return config_file

    return write


@pytest.fixture
def lai_config() -> LaiConfig:
    """
    Return standard LAI alignment settings.
    """
    return LaiConfig(None, "bilinear", 2, 0)


@pytest.fixture
def run_config(tmp_path: Path, lai_config: LaiConfig) -> RunConfig:
    """
    Return a basin setup configuration rooted in the temporary directory.
    """
    return RunConfig(
        topo_file=tmp_path / "topo.nc",
        vegetation_height=VegetationHeightConfig(
            tmp_path / "height.tif", "cubic", 30.0
        ),
        nlcd=NlcdConfig(tmp_path / "nlcd.tif", "mode"),
        sentinel_hub=SentinelHubConfig(
            start_date=date(2025, 8, 17),
            end_date=date(2025, 11, 2),
            resolution=80,
            padding_degrees=0.01,
            max_cloud_cover=0.25,
            output_dir=tmp_path / "lai_data",
        ),
        lai=lai_config,
        qaqc_dir=tmp_path / "qaqc",
        logging=LoggingConfig(logging.INFO),
    )


@pytest.fixture
def topo_grid(tmp_path: Path) -> TopoGrid:
    """
    Return a small projected topo grid for raster tests.
    """
    projection = osr.SpatialReference()
    projection.ImportFromEPSG(3857)

    return TopoGrid(
        topo_file=tmp_path / "topo.nc",
        width=4,
        height=4,
        geotransform=(0, 0.5, 0, 2, 0, -0.5),
        projection=projection.ExportToWkt(),
        bounds=(0, 0, 2, 2),
        wgs84_bbox=(0, 0, 1, 1),
    )


@pytest.fixture
def canopy_arrays() -> dict[str, np.ndarray]:
    """
    Return aligned canopy arrays for pipeline and QA/QC tests.
    """
    return {
        "vegetation_height": np.full((2, 2), 10, dtype=np.float32),
        "nlcd": np.full((2, 2), 42, dtype=np.uint8),
        "lai": np.ones((2, 2), dtype=np.float32),
        "veg_k": np.full((2, 2), 0.05, dtype=np.float32),
        "veg_tau": np.full((2, 2), 0.45, dtype=np.float32),
    }


@pytest.fixture
def lai_alignment(canopy_arrays: dict[str, np.ndarray]) -> LaiAlignment:
    """
    Return aligned LAI arrays from before and after nodata filling.
    """
    lai = canopy_arrays["lai"]

    return LaiAlignment(lai.copy(), lai.copy(), -999)
