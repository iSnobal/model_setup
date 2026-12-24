import numpy as np

from model_setup.canopy import CanopyParameters


def test_applies_lai_and_nlcd_rules():
    """
    Apply evergreen calculations and class-specific overrides.
    """
    lai = np.array([[1.0, 1.0, 1.0, 1.0]], dtype=np.float32)
    vegetation_height = np.array([[10.0, 10.0, 10.0, 10.0]], dtype=np.float32)
    nlcd = np.array([[42, 41, 43, 11]], dtype=np.uint8)

    k, tau = CanopyParameters().calculate(lai, vegetation_height, nlcd, 30.0)

    np.testing.assert_allclose(k, [[0.05, 0.025, 0.033, 0]])
    np.testing.assert_allclose(tau, [[1 - (0.29 * np.log(1) + 0.55), 0.44, 0.30, 1]])


def test_limits_large_vegetation_heights():
    """
    Cap vegetation height at the configured maximum.
    """
    lai = np.array([[1.0]], dtype=np.float32)
    vegetation_height = np.array([[31.0]], dtype=np.float32)
    nlcd = np.array([[42]], dtype=np.uint8)

    k, tau = CanopyParameters().calculate(lai, vegetation_height, nlcd, 30.0)

    np.testing.assert_allclose(k, [[1.0 / 60.0]])
    np.testing.assert_allclose(tau, [[0.45]])


def test_starts_with_default_tau_and_k():
    """
    Start every pixel with k at 0 and tau at 1.
    """
    lai = np.array([[1.0]], dtype=np.float32)
    vegetation_height = np.array([[10.0]], dtype=np.float32)
    # Use an NLCD class that is not configured for overrides.
    nlcd = np.array([[99]], dtype=np.uint8)

    k, tau = CanopyParameters().calculate(lai, vegetation_height, nlcd, 30.0)

    np.testing.assert_array_equal(k, [[0]])
    np.testing.assert_array_equal(tau, [[1]])


def test_does_not_mutate_canopy_inputs():
    """
    Leave source LAI and vegetation height arrays unchanged.
    """
    lai = np.array([[0.0, 1.0]], dtype=np.float32)
    vegetation_height = np.array([[1.0, 31.0]], dtype=np.float32)
    nlcd = np.array([[42, 42]], dtype=np.uint8)
    expected_lai = lai.copy()
    expected_height = vegetation_height.copy()

    CanopyParameters().calculate(lai, vegetation_height, nlcd, 30.0)

    np.testing.assert_array_equal(lai, expected_lai)
    np.testing.assert_array_equal(vegetation_height, expected_height)
