from pathlib import Path

import numpy as np
import pytest
from osgeo import gdal, osr

from model_setup.config import LaiConfig
from model_setup.raster import RasterAligner
from model_setup.topo import TopoGrid


@pytest.fixture
def aligner(topo_grid: TopoGrid, lai_config: LaiConfig) -> RasterAligner:
    """
    Return a raster aligner for the synthetic topo grid.
    """
    return RasterAligner(topo_grid, lai_config)


def _write_raster(path: Path, values: np.ndarray, nodata: float | None = None) -> None:
    """
    Write a small projected GeoTIFF fixture.
    """
    driver = gdal.GetDriverByName("GTiff")
    dataset = driver.Create(
        str(path),
        values.shape[1],
        values.shape[0],
        1,
        gdal.GDT_Float32,
    )
    dataset.SetGeoTransform((0, 1, 0, 2, 0, -1))

    projection = osr.SpatialReference()
    projection.ImportFromEPSG(3857)
    dataset.SetProjection(projection.ExportToWkt())

    band = dataset.GetRasterBand(1)
    if nodata is not None:
        band.SetNoDataValue(nodata)
    band.WriteArray(values)
    band.FlushCache()
    dataset = None


def test_aligns_vegetation_height_and_nlcd(tmp_path: Path, aligner: RasterAligner):
    """
    Align vegetation height and categorical classes to the target grid.
    """
    source_file = tmp_path / "source.tif"
    values = np.array([[1, 2], [3, 4]], dtype=np.float32)
    _write_raster(source_file, values)

    height = aligner.align_vegetation_height(source_file, "cubic")
    nlcd = aligner.align_nlcd(source_file, "mode")

    assert height.shape == (4, 4)
    assert nlcd.shape == (4, 4)


def test_fills_lai_nodata(tmp_path: Path, aligner: RasterAligner):
    """
    Fill a nodata pixel in the aligned LAI raster.
    """
    source_file = tmp_path / "lai.tif"
    values = np.array([[2, -999], [3, 4]], dtype=np.float32)
    _write_raster(source_file, values, nodata=-999)

    alignment = aligner.align_lai(source_file)
    alignment.validate()

    assert alignment.before_fill.shape == (4, 4)
    assert np.any(alignment.before_fill == -999)
    assert alignment.after_fill.shape == (4, 4)
    assert not np.any(alignment.after_fill == -999)
