import numpy as np
import pytest

from model_setup.raster import LaiAlignment


def test_accepts_filled_lai():
    """
    Accept a filled LAI raster without nodata or NaN pixels.
    """
    alignment = LaiAlignment(
        np.array([[1, -999]], dtype=np.float32),
        np.ones((1, 2), dtype=np.float32),
        -999,
    )

    alignment.validate()


@pytest.mark.parametrize("invalid_value", [-999, np.nan])
def test_rejects_invalid_lai(invalid_value: float):
    """
    Reject nodata or NaN pixels after filling.
    """
    alignment = LaiAlignment(
        np.ones((1, 2), dtype=np.float32),
        np.array([[1, invalid_value]], dtype=np.float32),
        -999,
    )

    with pytest.raises(ValueError, match="no-data or NaN pixels remain"):
        alignment.validate()
