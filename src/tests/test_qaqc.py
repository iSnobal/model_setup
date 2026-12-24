from pathlib import Path
from unittest.mock import patch

import numpy as np

from model_setup.qaqc import write_lai_qaqc_plots, write_qaqc_plots


def test_writes_all_qaqc_plots(tmp_path: Path):
    """
    Write the complete set of QA/QC plots.
    """
    vegetation_height = np.array([[0, 5], [10, 15]], dtype=np.float32)
    nlcd = np.array([[71, 42], [42, 41]], dtype=np.uint8)
    lai = np.ones((2, 2), dtype=np.float32)
    veg_k = np.full((2, 2), 0.05, dtype=np.float32)
    veg_tau = np.full((2, 2), 0.45, dtype=np.float32)

    write_qaqc_plots(
        tmp_path / "qaqc",
        vegetation_height,
        nlcd,
        veg_k,
        veg_tau,
    )
    write_lai_qaqc_plots(tmp_path / "qaqc", lai, lai, -999)

    expected = {
        "vegetation_height.png",
        "vegetation_height_histogram.png",
        "lai_before_fill.png",
        "lai_after_fill.png",
        "veg_k.png",
        "veg_tau.png",
        "evergreen_k_histogram.png",
        "evergreen_tau_histogram.png",
        "nlcd_classes.png",
    }
    assert {path.name for path in (tmp_path / "qaqc").iterdir()} == expected


def test_masks_lai_nodata_for_plotting(tmp_path: Path):
    """
    Replace LAI nodata with NaN in plot arrays.
    """
    lai = np.array([[1, -999]], dtype=np.float32)

    with patch("model_setup.qaqc._write_map") as write_map:
        write_lai_qaqc_plots(tmp_path / "qaqc", lai, lai, -999)

    for call in write_map.call_args_list:
        plotted = call.args[1]
        assert np.isnan(plotted[0, 1])

    assert lai[0, 1] == -999
