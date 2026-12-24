from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class LaiAlignment:
    """
    LAI arrays before and after filling nodata pixels.
    """

    before_fill: NDArray[np.float32]
    after_fill: NDArray[np.float32]
    nodata: float | None

    def validate(self) -> None:
        """
        Raise when nodata or NaN pixels remain after filling.

        Raises
        ------
        ValueError
            Raised when invalid pixels remain.
        """
        invalid = np.isnan(self.after_fill)

        if self.nodata is not None:
            invalid |= self.after_fill == self.nodata

        remaining_nodata = np.count_nonzero(invalid)

        if remaining_nodata:
            raise ValueError(f"{remaining_nodata} no-data or NaN pixels remain")
