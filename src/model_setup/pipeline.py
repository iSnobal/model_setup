import logging

from .canopy import CanopyParameters
from .config import RunConfig
from .qaqc import write_lai_qaqc_plots, write_qaqc_plots
from .raster import RasterAligner
from .sentinel import SentinelHubClient
from .topo import TopoGrid, TopoReader, TopoWriter

logger = logging.getLogger(__name__)


def run(config: RunConfig) -> None:
    """
    Prepare vegetation data and update the topo NetCDF file.

    Parameters
    ----------
    config
        Basin setup run configuration.
    """
    logger.info("Loading topo grid")
    topo_grid = TopoGrid.from_file(config.topo_file)
    aligner = RasterAligner(
        topo_grid=topo_grid,
        lai_config=config.lai,
    )

    topo_reader = TopoReader(config.topo_file)

    if config.vegetation_height is None:
        logger.info("Reading vegetation height from topo.nc")
        vegetation_height = topo_reader.vegetation_height()
        max_vegetation_height = None
    else:
        logger.info("Aligning vegetation height")
        vegetation_height = aligner.align_vegetation_height(
            config.vegetation_height.file,
            config.vegetation_height.resampling,
        )
        max_vegetation_height = config.vegetation_height.max_vegetation_height

    if config.nlcd is None:
        logger.info("Reading NLCD from topo.nc")
        nlcd = topo_reader.nlcd()
    else:
        logger.info("Aligning NLCD")
        nlcd = aligner.align_nlcd(
            config.nlcd.file,
            config.nlcd.resampling,
        )

    if config.lai.file is None:
        logger.info("Requesting Sentinel Hub LAI")
        lai_file = SentinelHubClient(config, topo_grid).download_lai()
    else:
        logger.info("Using configured LAI file")
        lai_file = config.lai.file

    logger.info("Aligning and filling LAI")
    lai_alignment = aligner.align_lai(lai_file)

    logger.info("Writing LAI QA/QC plots")
    write_lai_qaqc_plots(
        config.qaqc_dir,
        lai_alignment.before_fill,
        lai_alignment.after_fill,
    )
    lai_alignment.validate()
    lai = lai_alignment.after_fill

    logger.info("Calculating canopy parameters")
    veg_k, veg_tau = CanopyParameters().calculate(
        lai,
        vegetation_height,
        nlcd,
        max_vegetation_height,
    )

    logger.info("Writing QA/QC plots")
    write_qaqc_plots(
        config.qaqc_dir,
        vegetation_height,
        nlcd,
        veg_k,
        veg_tau,
    )

    logger.info("Updating topo.nc")
    TopoWriter(config.topo_file, (topo_grid.height, topo_grid.width)).write(
        {
            "veg_height": vegetation_height,
            "nlcd": nlcd,
            "veg_k": veg_k,
            "veg_tau": veg_tau,
        }
    )
