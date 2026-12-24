from pathlib import Path

import netCDF4 as nc
import numpy as np
import pytest

from model_setup.topo import TopoWriter


@pytest.fixture
def topo_file(tmp_path: Path) -> Path:
    """
    Return a minimal topo NetCDF with existing float variables.
    """
    path = tmp_path / "topo.nc"
    with nc.Dataset(path, mode="w") as dataset:
        dataset.createDimension("y", 2)
        dataset.createDimension("x", 2)
        dataset.createVariable("projection", "i4")

        for name in ("veg_height", "veg_k", "veg_tau"):
            dataset.createVariable(name, "f4", ("y", "x"))

    return path


def test_updates_topo_and_creates_nlcd(topo_file: Path):
    """
    Update vegetation variables and create missing NLCD data.
    """
    writer = TopoWriter(topo_file, (2, 2))
    vegetation_height = np.full((2, 2), 10, dtype=np.float32)
    nlcd = np.full((2, 2), 42, dtype=np.uint8)
    veg_k = np.full((2, 2), 0.05, dtype=np.float32)
    veg_tau = np.full((2, 2), 0.45, dtype=np.float32)

    writer.write(
        {
            "veg_height": vegetation_height,
            "nlcd": nlcd,
            "veg_k": veg_k,
            "veg_tau": veg_tau,
        }
    )

    with nc.Dataset(topo_file) as dataset:
        np.testing.assert_array_equal(
            dataset.variables["veg_height"][:], vegetation_height
        )
        np.testing.assert_array_equal(dataset.variables["nlcd"][:], nlcd)
        assert dataset.variables["nlcd"].datatype == np.dtype("uint8")
        assert dataset.variables["nlcd"].getncattr("grid_mapping") == "projection"


def test_creates_all_missing_vegetation_variables(tmp_path: Path):
    """
    Create each configured vegetation variable when it is absent.
    """
    topo_file = tmp_path / "topo.nc"
    with nc.Dataset(topo_file, mode="w") as dataset:
        dataset.createDimension("y", 2)
        dataset.createDimension("x", 2)
        dataset.createVariable("projection", "i4")

    values = np.ones((2, 2), dtype=np.float32)
    nlcd = np.full((2, 2), 42, dtype=np.uint8)

    TopoWriter(topo_file, (2, 2)).write(
        {
            "veg_height": values,
            "nlcd": nlcd,
            "veg_k": values,
            "veg_tau": values,
        }
    )

    with nc.Dataset(topo_file) as dataset:
        for name in ("veg_height", "veg_k", "veg_tau", "nlcd"):
            assert name in dataset.variables
            assert dataset.variables[name].getncattr("grid_mapping") == "projection"
        assert dataset.variables["veg_height"].datatype == np.dtype("float32")
        assert dataset.variables["veg_k"].datatype == np.dtype("float32")
        assert dataset.variables["veg_tau"].datatype == np.dtype("float32")
        assert dataset.variables["nlcd"].datatype == np.dtype("uint8")


def test_updates_existing_nlcd(topo_file: Path):
    """
    Replace values in an existing NLCD variable.
    """
    with nc.Dataset(topo_file, mode="a") as dataset:
        dataset.createVariable("nlcd", "u1", ("y", "x"))

    writer = TopoWriter(topo_file, (2, 2))
    nlcd = np.full((2, 2), 43, dtype=np.uint8)
    writer.write(
        {
            "veg_height": np.zeros((2, 2), dtype=np.float32),
            "nlcd": nlcd,
            "veg_k": np.zeros((2, 2), dtype=np.float32),
            "veg_tau": np.ones((2, 2), dtype=np.float32),
        }
    )

    with nc.Dataset(topo_file) as dataset:
        np.testing.assert_array_equal(dataset.variables["nlcd"][:], nlcd)
