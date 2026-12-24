from pathlib import Path

import netCDF4 as nc
import numpy as np

from model_setup.topo import TopoReader


def test_reads_vegetation_inputs(tmp_path: Path):
    """
    Read vegetation height and NLCD arrays from topo.
    """
    topo_file = tmp_path / "topo.nc"
    vegetation_height = np.full((2, 2), 10, dtype=np.float32)
    nlcd = np.full((2, 2), 42, dtype=np.uint8)

    with nc.Dataset(topo_file, mode="w") as dataset:
        dataset.createDimension("y", 2)
        dataset.createDimension("x", 2)
        height_variable = dataset.createVariable("veg_height", "f4", ("y", "x"))
        nlcd_variable = dataset.createVariable("nlcd", "u1", ("y", "x"))
        height_variable[:] = vegetation_height
        nlcd_variable[:] = nlcd

    reader = TopoReader(topo_file)

    np.testing.assert_array_equal(reader.vegetation_height(), vegetation_height)
    np.testing.assert_array_equal(reader.nlcd(), nlcd)
