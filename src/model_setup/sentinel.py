from pathlib import Path

from sentinelhub import (
    CRS,
    BBox,
    DataCollection,
    MimeType,
    SentinelHubRequest,
    SHConfig,
    bbox_to_dimensions,
)

from .config import RunConfig
from .config.sentinel_hub import SentinelHubConfig
from .topo import TopoGrid

EVALSCRIPT_FILE = Path(__file__).parent / "evalscripts" / "sentinel_lai.js"
EVALSCRIPT = EVALSCRIPT_FILE.read_text(encoding="utf-8")
CONFIGURATION_URL = "https://sentinelhub-py.readthedocs.io/en/latest/configure.html"


class SentinelHubClient:
    """
    Request LAI from Sentinel Hub for a topo grid.
    """

    SENTINEL2_L2A_ID = "s2l2a"

    def __init__(self, run_config: RunConfig, topo_grid: TopoGrid) -> None:
        """
        Configure access and load the bundled JavaScript to execute on the Copernicus Hub.

        Parameters
        ----------
        run_config
            Basin setup configuration.
        topo_grid
            Target topo grid and WGS84 bounds.
        """
        self.run_config = run_config
        self.topo_grid = topo_grid
        request_config = run_config.sentinel_hub

        if request_config is None:
            raise ValueError("Sentinel Hub configuration is not available")

        self.request_config: SentinelHubConfig = request_config
        self.sh_config = SHConfig()
        if not self.sh_config.sh_client_id or not self.sh_config.sh_client_secret:
            raise ValueError(
                "Sentinel Hub OAuth credentials are not configured. "
                f"Configure sh_client_id and sh_client_secret first: "
                f"{CONFIGURATION_URL}"
            )

    def download_lai(self) -> Path:
        """
        Request and save the configured Sentinel Hub LAI.

        Returns
        -------
        Path
            Exact path of the saved TIFF response.
        """
        bbox = self.padded_bbox()
        size = bbox_to_dimensions(
            bbox, resolution=self.request_config.resolution
        )

        request = SentinelHubRequest(
            data_folder=str(self.request_config.output_dir),
            evalscript=EVALSCRIPT,
            input_data=[
                SentinelHubRequest.input_data(
                    data_collection=DataCollection.SENTINEL2_L2A.define_from(
                        self.SENTINEL2_L2A_ID,
                        service_url=self.sh_config.sh_base_url,
                    ),
                    time_interval=self.request_config.time_interval,
                    maxcc=self.request_config.max_cloud_cover,
                )
            ],
            responses=[SentinelHubRequest.output_response("default", MimeType.TIFF)],
            bbox=bbox,
            size=size,
            config=self.sh_config,
        )

        relative_path = Path(request.get_filename_list()[0])
        request.save_data(raise_download_errors=True, show_progress=False)

        return self.request_config.output_dir / relative_path

    def padded_bbox(self) -> BBox:
        """
        Expand the topo WGS84 bounds for a Sentinel Hub request.

        Padding provides source coverage at raster edges and for swaths that do
        not align exactly with the topo bounds. The topo grid is not changed.

        Returns
        -------
        BBox
            Padded request bounds in WGS84 coordinates.
        """
        west, south, east, north = self.topo_grid.wgs84_bbox
        padding = self.request_config.padding_degrees

        return BBox(
            bbox=(
                west - padding,
                south - padding,
                east + padding,
                north + padding,
            ),
            crs=CRS.WGS84,
        )
