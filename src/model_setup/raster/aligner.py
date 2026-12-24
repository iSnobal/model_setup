from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from osgeo import gdal

from ..config.lai import LaiConfig
from ..topo.grid import TopoGrid
from .lai_alignment import LaiAlignment

gdal.UseExceptions()

RESAMPLING_CONSTANTS = {
    "nearest": "GRA_NearestNeighbour",
    "bilinear": "GRA_Bilinear",
    "cubic": "GRA_Cubic",
    "cubicspline": "GRA_CubicSpline",
    "average": "GRA_Average",
    "mode": "GRA_Mode",
}


class RasterAligner:
    """
    Align source rasters to a topo grid with GDAL.
    """

    def __init__(
        self,
        topo_grid: TopoGrid,
        lai_config: LaiConfig,
    ) -> None:
        """
        Configure raster resampling and nodata filling.

        Parameters
        ----------
        topo_grid
            Target topo grid geometry.
        lai_config
            LAI raster alignment settings.
        """
        self.topo_grid = topo_grid
        self.lai_config = lai_config

    def align_vegetation_height(
        self, source_file: Path, resampling: str
    ) -> NDArray[np.float32]:
        """
        Warp vegetation height onto the topo grid.

        Parameters
        ----------
        source_file
            Source vegetation-height raster.
        resampling
            GDAL resampling method.

        Returns
        -------
        NDArray[np.float32]
            Vegetation height on the topo grid.
        """
        aligned = self._warp(source_file, resampling)
        return aligned.GetRasterBand(1).ReadAsArray()

    def align_nlcd(self, source_file: Path, resampling: str) -> NDArray[np.uint8]:
        """
        Warp NLCD classes onto the topo grid.

        Parameters
        ----------
        source_file
            Source NLCD raster.
        resampling
            GDAL resampling method.

        Returns
        -------
        NDArray[np.uint8]
            NLCD classes on the topo grid.
        """
        aligned = self._warp(source_file, resampling)
        return aligned.GetRasterBand(1).ReadAsArray()

    def align_lai(self, source_file: Path) -> LaiAlignment:
        """
        Warp LAI onto the topo grid and fill nodata pixels.

        Parameters
        ----------
        source_file
            Source LAI raster.

        Returns
        -------
        LaiAlignment
            LAI on the topo grid before and after filling nodata pixels.
        """
        lai_dataset = gdal.Open(str(source_file), gdal.GA_ReadOnly)
        lai_band = lai_dataset.GetRasterBand(1)
        nodata = lai_band.GetNoDataValue()

        aligned = self._warp(
            lai_dataset,
            self.lai_config.resampling,
            source_nodata=nodata,
            destination_nodata=nodata,
        )
        aligned_band = aligned.GetRasterBand(1)
        before_fill = aligned_band.ReadAsArray()

        gdal.FillNodata(
            targetBand=aligned_band,
            maskBand=aligned_band.GetMaskBand(),
            maxSearchDist=self.lai_config.fill_search_distance,
            smoothingIterations=self.lai_config.fill_smoothing_iterations,
        )
        aligned_band.FlushCache()

        after_fill = aligned_band.ReadAsArray()
        aligned_band = None
        lai_band = None
        aligned.Close()
        lai_dataset.Close()

        return LaiAlignment(before_fill, after_fill, nodata)

    def _warp(
        self,
        source_file: Path | gdal.Dataset,
        resampling: str,
        source_nodata: float | None = None,
        destination_nodata: float | None = None,
    ) -> gdal.Dataset:
        """
        Warp a raster onto the target topo grid.

        Returns
        -------
        gdal.Dataset
            In-memory GDAL dataset on the topo grid.
        """
        options = gdal.WarpOptions(
            format="MEM",
            dstSRS=self.topo_grid.projection,
            outputBounds=self.topo_grid.bounds,
            width=self.topo_grid.width,
            height=self.topo_grid.height,
            resampleAlg=self._resampling_constant(resampling),
            srcNodata=source_nodata,
            dstNodata=destination_nodata,
        )

        aligned = gdal.Warp(
            "",
            str(source_file) if isinstance(source_file, Path) else source_file,
            options=options,
        )

        return aligned

    @staticmethod
    def _resampling_constant(name: str) -> int:
        """
        Return a configured GDAL resampling constant.
        """
        constant_name = RESAMPLING_CONSTANTS[name.lower()]
        return getattr(gdal, constant_name)
