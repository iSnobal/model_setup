import numpy as np
from numpy.typing import NDArray

# Lower limit for values considered valid.
LAI_FLOOR = 0.001
# Minimum vegetation height in meters for canopy calculation.
MIN_VEGETATION_HEIGHT = 2
EVERGREEN = 42
# Maximum value from Link and Marks (1999); see BASIN_SETUP.md.
EVERGREEN_K_MAX = 0.074

ZERO_TAU_TYPES = [
    11,  # Open Water
    12,  # Perennial Ice/Snow
    21,  # Developed, Open Space
    22,  # Developed, Low Intensity
    23,  # Developed, Medium Intensity
    24,  # Developed, High Intensity
    31,  # Barren Land (Rock/Sand/Clay)
    51,  # Dwarf Scrub (Alaska)
    52,  # Shrub/Scrub
    71,  # Grassland/Herbaceous
    72,  # Sedge/Herbaceous (Alaska)
    73,  # Lichens (Alaska)
    74,  # Moss (Alaska)
    81,  # Pasture/Hay
    82,  # Cultivated Crops
    90,  # Woody Wetlands
    95,  # Emergent Herbaceous Wetlands
    92,  # Aquaculture
]

# Deciduous and mixed classes retain the Link and Marks (1999) defaults.
NLCD_TAU_K = {
    41: {"k": 0.025, "tau": 0.44},
    43: {"k": 0.033, "tau": 0.30},
}


class CanopyParameters:
    """
    Calculate canopy transmissivity and extinction coefficients.
    """

    def calculate(
        self,
        lai: NDArray[np.float32],
        vegetation_height: NDArray[np.float32],
        nlcd: NDArray[np.uint8],
        max_vegetation_height: float | None,
    ) -> tuple[NDArray[np.float32], NDArray[np.float32]]:
        """
        Calculate ``veg_k`` and ``veg_tau`` from aligned canopy inputs.

        Parameters
        ----------
        lai
            Leaf area index on the topo grid.
        vegetation_height
            Vegetation height in meters on the topo grid.
        nlcd
            NLCD land-cover classes on the topo grid.
        max_vegetation_height
            Maximum vegetation height retained in the LAI calculation, if set.

        Returns
        -------
        tuple[NDArray[np.float32], NDArray[np.float32]]
            The extinction coefficient and canopy transmissivity arrays.
        """
        lai_values = lai.copy()
        height_values = vegetation_height.copy()

        # Avoid non-positive LAI in the logarithm and cap implausible heights.
        lai_values[lai_values <= 0] = LAI_FLOOR
        if max_vegetation_height is not None:
            height_values = np.minimum(height_values, max_vegetation_height)

        # LAI-derived tau represents diffuse and thermal transmission.
        tau_lai = 1 - (0.29 * np.log(lai_values) + 0.55)
        tau_lai[lai_values < 0.15] = 1
        tau_lai[lai_values > 4.72] = 0
        tau_lai[height_values <= MIN_VEGETATION_HEIGHT] = 1

        # LAI-derived k ("mu") represents direct solar extinction.
        k_lai = np.divide(
            lai_values,
            2 * height_values,
            out=np.zeros_like(lai_values, dtype=np.float32),
            where=height_values != 0,
        )
        k_lai[height_values <= MIN_VEGETATION_HEIGHT] = 0
        # Keep the maximum extinction coefficient within the Link and Marks (1999) range.
        k_lai[k_lai > EVERGREEN_K_MAX] = EVERGREEN_K_MAX

        k = np.zeros_like(lai_values, dtype=np.float32)
        tau = np.ones_like(lai_values, dtype=np.float32)

        # Evergreen pixels use the LAI-derived values.
        evergreen = nlcd == EVERGREEN
        k[evergreen] = k_lai[evergreen]
        tau[evergreen] = tau_lai[evergreen]

        for nlcd_class, values in NLCD_TAU_K.items():
            # Deciduous and mixed pixels retain Link and Marks (1999) defaults.
            mask = nlcd == nlcd_class
            k[mask] = values["k"]
            tau[mask] = values["tau"]

        # Open and low-vegetation classes use no canopy extinction and full
        # transmissivity.
        open_types = np.isin(nlcd, ZERO_TAU_TYPES)
        k[open_types] = 0
        tau[open_types] = 1

        return k, tau
