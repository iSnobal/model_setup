from dataclasses import dataclass
from pathlib import Path

from osgeo import gdal, osr

gdal.UseExceptions()


@dataclass(frozen=True)
class TopoGrid:
    """
    Geometry and coordinate systems for a topo NetCDF grid.
    """

    topo_file: Path
    width: int
    height: int
    geotransform: tuple[float, float, float, float, float, float]
    projection: str
    bounds: tuple[float, float, float, float]
    wgs84_bbox: tuple[float, float, float, float]

    @classmethod
    def from_file(cls, topo_file: Path) -> TopoGrid:
        """
        Read the target grid geometry from the topo DEM variable.

        Parameters
        ----------
        topo_file
            Path to the topo NetCDF file.

        Returns
        -------
        TopoGrid
            Target grid geometry and coordinate systems.
        """
        dataset = gdal.Open(f"NETCDF:{topo_file}:dem", gdal.GA_ReadOnly)

        geotransform = dataset.GetGeoTransform()
        width = dataset.RasterXSize
        height = dataset.RasterYSize
        projection = dataset.GetProjection()
        dataset.Close()

        x_min = geotransform[0]
        x_max = geotransform[0] + width * geotransform[1]
        y_min = geotransform[3] + height * geotransform[5]
        y_max = geotransform[3]

        source_crs = osr.SpatialReference()
        source_crs.ImportFromWkt(projection)
        source_crs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)

        wgs84 = osr.SpatialReference()
        wgs84.ImportFromEPSG(4326)
        wgs84.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)

        transform = osr.CoordinateTransformation(source_crs, wgs84)
        west, south = transform.TransformPoint(x_min, y_min)[:2]
        east, north = transform.TransformPoint(x_max, y_max)[:2]

        bbox = (west, south, east, north)

        return cls(
            topo_file=topo_file,
            width=width,
            height=height,
            geotransform=geotransform,
            projection=projection,
            bounds=(x_min, y_min, x_max, y_max),
            wgs84_bbox=bbox,
        )
