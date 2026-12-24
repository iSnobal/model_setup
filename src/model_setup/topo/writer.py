from pathlib import Path
from types import MappingProxyType

import netCDF4 as nc
import numpy as np
from numpy.typing import NDArray


class TopoWriter:
    """
    Writer for vegetation data in a topo NetCDF file.
    """

    VARIABLE_OPTIONS = MappingProxyType(
        {
            "compression": "zstd",
            "complevel": 6,
            "shuffle": True,
            "quantize_mode": "BitRound",
        }
    )
    GRID_MAPPING = "projection"
    DIMENSIONS = ("y", "x")

    NETCDF_VARIABLE_TYPES = MappingProxyType(
        {
            "veg_height": np.float32,
            "veg_k": np.float32,
            "veg_tau": np.float32,
            "nlcd": np.uint8,
        }
    )

    def __init__(self, topo_file: Path, shape: tuple[int, int]) -> None:
        """
        Configure the topo destination.

        Parameters
        ----------
        topo_file
            Path to the topo NetCDF file.
        shape
            Topo grid shape as rows and columns.
        """
        self.topo_file = topo_file
        self.shape = shape

    def write(self, variables: dict[str, NDArray[np.generic]]) -> None:
        """
        Write vegetation inputs and canopy parameters.

        Parameters
        ----------
        variables
            Variable names and arrays to write to the topo file.
        """
        with nc.Dataset(self.topo_file, mode="a") as dataset:
            for name, values in variables.items():
                self._write_variable(dataset, name, values)

    def _write_variable(
        self,
        dataset: nc.Dataset,
        name: str,
        values: NDArray[np.generic],
    ) -> None:
        """
        Update an existing NetCDF variable or create it.
        """
        if name in dataset.variables:
            variable = dataset.variables[name]
        else:
            variable = dataset.createVariable(
                name,
                self.NETCDF_VARIABLE_TYPES[name],
                self.DIMENSIONS,
                chunksizes=self.shape,
                **self.VARIABLE_OPTIONS,
            )
            variable.setncattr("grid_mapping", self.GRID_MAPPING)

        variable[:] = values
