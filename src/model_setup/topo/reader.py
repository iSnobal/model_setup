from pathlib import Path

import netCDF4 as nc
import numpy as np
from numpy.typing import NDArray


class TopoReader:
    """
    Read aligned vegetation inputs from a topo NetCDF file.
    """

    def __init__(self, topo_file: Path) -> None:
        """
        Configure the topo source.
        """
        self.topo_file = topo_file

    def vegetation_height(self) -> NDArray[np.float32]:
        """
        Read vegetation height from the topo file.
        """
        return self._read("veg_height")

    def nlcd(self) -> NDArray[np.uint8]:
        """
        Read NLCD classes from the topo file.
        """
        return self._read("nlcd")

    def _read(self, variable: str) -> NDArray[np.generic]:
        """
        Read one topo variable.
        """
        with nc.Dataset(self.topo_file) as dataset:
            return np.asarray(dataset.variables[variable][:])
