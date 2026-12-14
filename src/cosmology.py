"""Flat LCDM background cosmology: E(z), comoving and luminosity distances.

Everything here assumes a spatially flat universe containing matter (Om) and
a cosmological constant (1 - Om), with radiation neglected (z < 3).  The
distance integrals are evaluated on a fixed grid with the trapezoidal rule and
then interpolated: one vectorised pass serves all supernovae at once, which is
what makes thousands of likelihood evaluations cheap.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass

import numpy as np
from scipy.integrate import quad

#: Speed of light in km/s (the unit H0 is quoted in).
C_KM_S = 299_792.458
#: 1 pc in metres, used only to state the distance-modulus definition.
MPC_PER_10PC = 1.0e-5


@dataclass(frozen=True)
class FlatLCDM:
    """A flat LCDM background with matter density `Om` and Hubble constant `H0`."""

    Om: float = 0.3
    H0: float = 70.0
    z_max: float = 3.0
    n_grid: int = 4001

    def E(self, z: np.ndarray | float) -> np.ndarray:
        """Dimensionless expansion rate H(z)/H0 = sqrt(Om (1+z)^3 + 1 - Om)."""
        z = np.asarray(z, dtype=float)
        return np.sqrt(self.Om * (1.0 + z) ** 3 + (1.0 - self.Om))

    @functools.lru_cache(maxsize=32)
    def _grid(self) -> tuple[np.ndarray, np.ndarray]:
        """Tabulate the line-of-sight comoving distance on [0, z_max] in Mpc.

        Cached per (Om, H0, z_max, n_grid): during a fit the same cosmology is
        evaluated many times, and the integral depends on nothing else.
        """
        z = np.linspace(0.0, self.z_max, self.n_grid)
        inv_e = 1.0 / self.E(z)
        dz = np.diff(z)
        dc = np.concatenate([[0.0], np.cumsum(0.5 * (inv_e[1:] + inv_e[:-1]) * dz)])
        return z, dc * C_KM_S / self.H0

    def comoving_distance(self, z: np.ndarray | float) -> np.ndarray:
        """Line-of-sight comoving distance D_C(z) in Mpc (trapezoid on the grid)."""
        z_grid, dc_grid = self._grid()
        return np.interp(np.asarray(z, dtype=float), z_grid, dc_grid)

    def comoving_distance_quad(self, z: float) -> float:
        """Same integral with adaptive quadrature; used to verify the grid."""
        return quad(lambda x: 1.0 / self.E(x), 0.0, z, epsabs=1e-12, epsrel=1e-10)[0] * C_KM_S / self.H0

    def luminosity_distance(self, z: np.ndarray | float) -> np.ndarray:
        """Luminosity distance d_L = (1 + z) D_C in Mpc (flat universe)."""
        z = np.asarray(z, dtype=float)
        return (1.0 + z) * self.comoving_distance(z)

    def distance_modulus(self, z: np.ndarray | float) -> np.ndarray:
        """Distance modulus mu = 5 log10(d_L / 10 pc) in magnitudes."""
        return 5.0 * np.log10(self.luminosity_distance(z) / MPC_PER_10PC)

    def prediction(self, z: np.ndarray | float, M: float = -19.3) -> np.ndarray:
        """Apparent peak magnitude m = mu(z) + M for absolute magnitude M."""
        return self.distance_modulus(z) + M


def hubble_law_modulus(z: np.ndarray | float, H0: float = 70.0) -> np.ndarray:
    """Low-redshift limit mu ~ 5 log10(c z / H0 / 10 pc), the Hubble law."""
    z = np.asarray(z, dtype=float)
    return 5.0 * np.log10(C_KM_S * z / H0 / MPC_PER_10PC)


def einstein_de_sitter_luminosity_distance(z: np.ndarray | float, H0: float = 70.0) -> np.ndarray:
    """Exact d_L for Om = 1: 2 (c/H0)(1+z)[1 - 1/sqrt(1+z)] in Mpc.

    Used as an analytic reference: the numerical integral must reproduce it
    without any fitting freedom left.
    """
    z = np.asarray(z, dtype=float)
    return 2.0 * C_KM_S / H0 * (1.0 + z) * (1.0 - 1.0 / np.sqrt(1.0 + z))


def grid_convergence_error(Om: float = 0.3, n_check: int = 40, n_grid: int = 4001) -> float:
    """Largest relative difference between the grid integral and adaptive quadrature."""
    z = np.linspace(0.02, 1.5, n_check)
    grid = FlatLCDM(Om=Om, n_grid=n_grid).luminosity_distance(z)
    exact = np.array([FlatLCDM(Om=Om).comoving_distance_quad(float(zi)) for zi in z]) * (1 + z)
    return float(np.max(np.abs(grid / exact - 1.0)))
