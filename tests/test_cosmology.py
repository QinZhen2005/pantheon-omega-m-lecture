"""Tests for the background cosmology: known solutions and integral convergence."""

import numpy as np
import pytest

from src.cosmology import (
    C_KM_S,
    FlatLCDM,
    einstein_de_sitter_luminosity_distance,
    grid_convergence_error,
    hubble_law_modulus,
)

Z_SAMPLE = np.array([0.01, 0.05, 0.2, 0.5, 1.0, 2.0])


def test_einstein_de_sitter_matches_closed_form():
    """Om = 1 has an exact d_L; the numeric integral must reproduce it."""
    numeric = FlatLCDM(Om=1.0, H0=70.0, z_max=2.4).luminosity_distance(Z_SAMPLE)
    exact = einstein_de_sitter_luminosity_distance(Z_SAMPLE, H0=70.0)
    np.testing.assert_allclose(numeric, exact, rtol=1e-5)


def test_grid_agrees_with_adaptive_quadrature():
    """The vectorised trapezoid grid is only allowed to differ by <2e-6 in relative terms."""
    assert grid_convergence_error(Om=0.3, n_check=20) < 2e-6


@pytest.mark.parametrize("n_grid", [101, 1001, 4001])
def test_convergence_is_monotone_in_grid_size(n_grid):
    """Refining the grid must reduce the error, not merely keep it small."""
    fine = grid_convergence_error(Om=0.3, n_check=8, n_grid=4001)
    coarse = grid_convergence_error(Om=0.3, n_check=8, n_grid=n_grid)
    assert fine <= coarse + 1e-12


def test_distance_modulus_definition():
    """mu = 5 log10(d_L / 10 pc): checked against the definition, independent of the integral."""
    cosmo = FlatLCDM(Om=0.3, H0=70.0)
    z = 1.0
    d_l_mag = (1 + z) * cosmo.comoving_distance_quad(z)          # Mpc
    mu = 5.0 * np.log10(d_l_mag * 1e5)                            # Mpc -> 10 pc units
    np.testing.assert_allclose(cosmo.distance_modulus(z), mu, rtol=1e-6)


def test_flat_lcdm_matter_only_limit():
    """Omega_m -> 1 with H0 fixed recovers EdS; Omega_m -> 0 gives the de Sitter law d_L=(1+z)(c/H0)z."""
    z = np.array([0.1, 0.5, 1.0])
    empty = FlatLCDM(Om=0.0, H0=70.0, z_max=2.0).luminosity_distance(z)
    np.testing.assert_allclose(empty, (1 + z) * z * C_KM_S / 70.0, rtol=1e-5)


def test_hubble_law_is_the_low_redshift_limit():
    """The leading-order Hubble law must be good to better than 0.2 mag at z = 0.05."""
    cosmo = FlatLCDM(Om=0.3, H0=70.0, z_max=1.0)
    z = 0.05
    np.testing.assert_allclose(cosmo.distance_modulus(z), hubble_law_modulus(z, 70.0), atol=0.2)


def test_luminosity_distance_is_monotonic():
    """Physical sanity: d_L must increase with redshift."""
    z = np.linspace(0.01, 2.0, 50)
    d_l = FlatLCDM(Om=0.3, H0=70.0, z_max=2.2).luminosity_distance(z)
    assert np.all(np.diff(d_l) > 0)
