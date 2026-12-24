from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray

from .canopy import EVERGREEN, MIN_VEGETATION_HEIGHT

plt.switch_backend("Agg")

FIGURE_DPI = 300


def write_lai_qaqc_plots(
    output_dir: Path,
    before_fill: NDArray[np.float32],
    after_fill: NDArray[np.float32],
    nodata: float | None = None,
) -> None:
    """
    Write LAI maps before and after nodata filling.

    Parameters
    ----------
    output_dir
        Directory for QA/QC PNG files.
    before_fill
        Aligned LAI before nodata filling.
    after_fill
        Aligned LAI after nodata filling.
    nodata
        LAI nodata value to mask in plots.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    plot_before_fill = _mask_nodata(before_fill, nodata)
    plot_after_fill = _mask_nodata(after_fill, nodata)
    _write_map(
        output_dir / "lai_before_fill.png",
        plot_before_fill,
        "LAI before interpolation",
    )
    _write_map(
        output_dir / "lai_after_fill.png",
        plot_after_fill,
        "LAI after interpolation",
    )


def write_qaqc_plots(
    output_dir: Path,
    vegetation_height: NDArray[np.float32],
    nlcd: NDArray[np.uint8],
    veg_k: NDArray[np.float32],
    veg_tau: NDArray[np.float32],
) -> None:
    """
    Write QA/QC raster maps and histograms to a directory.

    Parameters
    ----------
    output_dir
        Directory for QA/QC PNG files.
    vegetation_height
        Aligned vegetation height.
    nlcd
        Aligned NLCD classes.
    veg_k
        Calculated extinction coefficient.
    veg_tau
        Calculated canopy transmissivity.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    _write_map(
        output_dir / "vegetation_height.png",
        vegetation_height,
        "Vegetation height",
        color_limit=(0, float(np.max(vegetation_height))),
    )
    _write_map(output_dir / "veg_k.png", veg_k, "K", color_limit=(0, 0.1))
    _write_map(output_dir / "veg_tau.png", veg_tau, "Tau", color_limit=(0, 1))

    _write_histogram(
        output_dir / "vegetation_height_histogram.png",
        vegetation_height,
        "Vegetation height",
        bins=np.arange(np.ceil(np.max(vegetation_height)) + 1),
    )

    evergreen = (nlcd == EVERGREEN) & (vegetation_height > MIN_VEGETATION_HEIGHT)
    _write_histogram(
        output_dir / "evergreen_k_histogram.png", veg_k[evergreen], "Evergreen K"
    )
    _write_histogram(
        output_dir / "evergreen_tau_histogram.png",
        veg_tau[evergreen],
        "Evergreen Tau",
    )

    classes, counts = np.unique(nlcd, return_counts=True)
    positions = np.arange(classes.size)
    figure, axis = plt.subplots(figsize=(10, 5), dpi=FIGURE_DPI)
    axis.bar(positions, counts)
    axis.set_xticks(positions, classes)
    axis.set_xlabel("NLCD class")
    axis.set_ylabel("Pixel count")
    axis.set_title("NLCD classes in the topo domain")
    figure.tight_layout()
    figure.savefig(output_dir / "nlcd_classes.png")
    plt.close(figure)


def _write_map(
    output_file: Path,
    values: NDArray[np.generic],
    title: str,
    color_limit: tuple[float, float] | None = None,
) -> None:
    """
    Write a raster map with a color bar.
    """
    color_map = plt.colormaps["viridis"].copy()
    color_map.set_bad(color="#CC79A7")
    figure, axis = plt.subplots(dpi=FIGURE_DPI)

    if color_limit is None:
        image = axis.imshow(values, cmap=color_map)
    else:
        image = axis.imshow(
            values,
            cmap=color_map,
            vmin=color_limit[0],
            vmax=color_limit[1],
        )

    axis.axis("off")
    axis.set_title(title)
    figure.colorbar(image, ax=axis)
    figure.tight_layout()
    figure.savefig(output_file)
    plt.close(figure)


def _mask_nodata(
    values: NDArray[np.float32], nodata: float | None
) -> NDArray[np.float32]:
    """
    Return plotting values with nodata replaced by NaN.
    """
    if nodata is None:
        return values

    plotted = values.copy()
    plotted[plotted == nodata] = np.nan

    return plotted


def _write_histogram(
    output_file: Path,
    values: NDArray[np.generic],
    title: str,
    bins: int | NDArray[np.floating] = 100,
) -> None:
    """
    Write a histogram.
    """
    counts, edges = np.histogram(values, bins=bins)
    figure, axis = plt.subplots(dpi=FIGURE_DPI)
    axis.stairs(counts, edges)
    axis.set_title(title)
    figure.tight_layout()
    figure.savefig(output_file)
    plt.close(figure)
