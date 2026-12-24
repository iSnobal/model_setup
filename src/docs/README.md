# Model setup CLI

This command line tool prepares vegetation data for a topo NetCDF.
It aligns vegetation height and NLCD rasters, reads an existing LAI file or
downloads LAI from Sentinel Hub, calculates canopy parameters, writes QA/QC
plots, and updates the topo file.

## Requirements

### Sentinel Hub credentials

Sentinel Hub credentials are required only when `[lai] file` is not configured.
When LAI must be downloaded, credentials must be available through the standard
`SHConfig` configuration. See the official [sentinelhub-py configuration
documentation](https://sentinelhub-py.readthedocs.io/en/latest/configure.html)
for setup instructions.

### Conda environment

Set up a conda environment with the required dependencies with the supplied [YAML file](../../conda/model_setup.yaml)

```bash
conda env create -f conda/model_setup.yaml
```

## CLI Configuration

The command reads a configuration file in INI format. The following sections make up one file:

### `[topo]`

Required.

- `file`: Path to the topo NetCDF updated by the command.

### `[vegetation_height]`

Optional. When omitted it is assumed that the topo contains the `veg_height` attribute.

- `file`: Source vegetation-height raster.
- `resampling`: GDAL resampling method used to align the raster.
- `max_vegetation_height`: Heights above this value are capped at this limit
  for the canopy calculation.

### `[nlcd]`

Optional. When omitted it is assumed that the topo contains the `nlcd` attribute.

- `file`: Source NLCD raster.
- `resampling`: GDAL resampling method used to align the raster.

### `[lai]`

Required.

- `file`: Optional path to a previously downloaded LAI raster. Leave it empty to
  request LAI from Sentinel Hub.
- `resampling`: GDAL resampling method used to align LAI.
- `fill_search_distance`: Maximum distance GDAL searches for valid pixels when
  filling nodata.
- `fill_smoothing_iterations`: Number of smoothing iterations used by the
  GDAL nodata fill.

### `[sentinel_hub]`

Required only when `[lai] file` is not set.

- `start_date` and `end_date`: Inclusive date range for the Sentinel-2 request.
- `resolution`: Requested output resolution in meters.
- `padding_degrees`: Padding added around the topo WGS84 bounds.
- `max_cloud_cover`: Maximum cloud cover fraction.
- `output_dir`: Directory receiving the Sentinel Hub response.

Omit this section when `[lai] file` is configured.

#### Sentinel Hub request

Sentinel Hub selects all Sentinel-2 L2A scenes between `start_date` and
`end_date` whose cloud cover is at or below `max_cloud_cover`. Each overpass is
evaluated separately instead of being merged into one scene before LAI is
calculated.

For each pixel, the evalscript excludes scenes whose Scene Classification Layer
is neither vegetation (class 4) nor bare soil (class 5). It calculates LAI from
each remaining scene, then writes the lowest non-negative LAI value found in the
date range. If no scene supplies an eligible value, the pixel is written as
nodata (`-999`) for the raster fill step.

#### Request padding

`padding_degrees` expands the Sentinel Hub request on every side of the topo
WGS84 bounds. The extra area gives the raster warp enough source coverage at
the domain edges and increases coverage for Sentinel swaths that do not align
exactly with the topo bounds. The topo grid and final LAI output are not
expanded; only the downloaded source extent is padded.

### `[output]`

Required.

- `qaqc_dir`: Directory for QA/QC plots.

### `[logging]`

Optional. Defaults to `INFO`.

- `level`: Minimum message level printed by the command. Supported values are
  `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL`.

Resampling values may be any supported GDAL `gdal.Warp` method:
`nearest`, `bilinear`, `cubic`, `cubicspline`, `average`, or `mode`.

### Example

```ini
[topo]
file = /data/iSnobal/model_setup/topo.nc

[vegetation_height]
file = /data/iSnobal/model_setup/Forest_height_2019_NAM_masked.tif
resampling = cubic
max_vegetation_height = 30.0

[nlcd]
file = /data/iSnobal/model_setup/NLCD_LndCov_2025.tif
resampling = mode

[sentinel_hub]
start_date = 2025-08-17
end_date = 2025-11-02
resolution = 80
padding_degrees = 0.01
max_cloud_cover = 0.25
output_dir = ./lai_data

[lai]
file = /data/iSnobal/model_setup/downloaded_lai.tiff
resampling = bilinear
fill_search_distance = 2
fill_smoothing_iterations = 0

[output]
qaqc_dir = ./qaqc

[logging]
level = INFO
```

## Run

From the repository root:

```bash
PYTHONPATH=src python -m model_setup config.ini
```

The command prints the current stage and then completes the following work:

1. Read the topo DEM grid, projection, bounds, and WGS84 extent.
2. Warp configured vegetation height and NLCD rasters, or read those variables
   from `topo.nc`.
3. Use the configured LAI file, or request Sentinel-2 L2A LAI from Sentinel Hub.
4. Warp LAI onto the topo grid and plot it before interpolation.
5. Fill LAI nodata gaps, plot the result, and check for remaining nodata or
   NaN pixels.
6. Calculate `veg_k` and `veg_tau`.
7. Write QA/QC plots.
8. Update `veg_height`, `nlcd`, `veg_k`, and `veg_tau` in `topo.nc`.

The command updates the topo file only after the aligned arrays and canopy
parameters have been calculated.

## Logging

The command-line tool uses the configured log level and prints a message for
each processing stage at INFO or above. Errors are written through the
command-line error handler with the relevant configuration detail.

## QA/QC output

The configured `qaqc_dir` receives these PNG files:

- `vegetation_height.png`
- `vegetation_height_histogram.png`
- `lai_before_fill.png`
- `lai_after_fill.png`
- `veg_k.png`
- `veg_tau.png`
- `evergreen_k_histogram.png`
- `evergreen_tau_histogram.png`
- `nlcd_classes.png`

## Canopy calculation

The raw LAI values are interpolated to the topo grid to fill in gaps.

Evergreen pixels use LAI-derived values. Deciduous and mixed pixels retain the
`k` and `tau` defaults from Link and Marks [1]. Open and low-vegetation NLCD classes and
vegetation heights under 2 meters receive `k = 0` and `tau = 1`.

Vegetation at or below 2 meters is treated as open regardless of its NLCD class
or LAI.

## References

[1] T. Link and D. Marks, "Distributed simulation of snowcover mass- and
energy-balance in the boreal forest," *Hydrological Processes*, vol. 13, pp.
2439-2452, 1999. doi:
<https://doi.org/10.1002/(SICI)1099-1085(199910)13:14/15%253C2439::AID-HYP866%253E3.0.CO;2-1>.

## Development

Run the test suite from the repository root:

```bash
pytest src/tests
```
