"""Likelihood, fit and uncertainty machinery for the supernova Hubble diagram.

The statistical model is the one used by the Pantheon+ cosmology analysis:

    chi2(Om, M) = r^T C^-1 r,   r = m_b_corr - [mu(Om, z) + M],

with a *non-diagonal* covariance C.  Two tricks keep this fast and readable:

1. Whiten once.  With C = L L^T (Cholesky), chi2 = |L^-1 r|^2, so every
   evaluation is a triangular solve instead of a matrix inverse.
2. Profile out M analytically.  The absolute magnitude enters linearly, so for
   fixed Om the best-fit M and the profiled chi2 have closed forms, leaving a
   one-dimensional minimisation over Om.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import brentq, minimize_scalar

from .cosmology import FlatLCDM


@dataclass(frozen=True)
class FitResult:
    """Outcome of a flat-LCDM fit with the absolute magnitude profiled out."""

    omega_m: float
    sigma: float
    sigma_fisher: float
    m_abs: float
    chi2: float
    dof: int
    label: str = ""

    @property
    def chi2_per_dof(self) -> float:
        return self.chi2 / self.dof

    def __str__(self) -> str:
        return (
            f"{self.label:>22s}  Om = {self.omega_m:.4f} +- {self.sigma:.4f}   "
            f"M = {self.m_abs:+.3f}   chi2/dof = {self.chi2_per_dof:.3f} ({self.dof} dof)"
        )


class SNLikelihood:
    """Gaussian likelihood for standardised peak magnitudes with covariance `cov`."""

    def __init__(self, z: np.ndarray, m: np.ndarray, cov: np.ndarray,
                 H0: float = 70.0, label: str = "") -> None:
        self.z = np.asarray(z, dtype=float)
        self.m = np.asarray(m, dtype=float)
        self.cov = np.asarray(cov, dtype=float)
        self.H0 = float(H0)
        self.label = label
        self.L = cholesky(self.cov, lower=True)
        # L^-1 1 and its squared norm: the two ingredients of the M profile.
        self._w_one = solve_triangular(self.L, np.ones_like(self.m), lower=True)
        self._one_dot = float(self._w_one @ self._w_one)

    # -- model -------------------------------------------------------------
    @property
    def information_on_M(self) -> float:
        """1^T C^-1 1: the Fisher information on the absolute magnitude, in mag^-2."""
        return self._one_dot

    def model(self, Om: float) -> np.ndarray:
        """Distance modulus at the supernova redshifts for matter density `Om`."""
        return FlatLCDM(Om=Om, H0=self.H0, z_max=float(self.z.max()) * 1.01).distance_modulus(self.z)

    def _whitened_residual(self, Om: float) -> np.ndarray:
        return solve_triangular(self.L, self.m - self.model(Om), lower=True)

    def best_fit_m(self, Om: float) -> float:
        """Analytic least-squares M for fixed Om, i.e. (1^T C^-1 r0) / (1^T C^-1 1)."""
        w = self._whitened_residual(Om)
        return float(self._w_one @ w / self._one_dot)

    def chi2(self, Om: float) -> float:
        """chi2 with M profiled out (a constant 25 is absorbed into M)."""
        w = self._whitened_residual(Om)
        return float(w @ w - (self._w_one @ w) ** 2 / self._one_dot)

    def residuals(self, Om: float) -> np.ndarray:
        """Data minus best-fit model, in magnitudes (not whitened)."""
        return self.m - self.model(Om) - self.best_fit_m(Om)

    def pulls(self, Om: float) -> np.ndarray:
        """Residuals divided by the marginal per-point error sqrt(diag C)."""
        return self.residuals(Om) / np.sqrt(np.diag(self.cov))

    def whitened_pulls(self, Om: float) -> np.ndarray:
        """Whitened residuals: unit variance, uncorrelated, if the model is right."""
        w = solve_triangular(self.L, self.residuals(Om), lower=True)
        return w / np.sqrt(self._one_dot / len(self.m))  # scale-free visual check

    # -- fit ---------------------------------------------------------------
    def _crossing(self, Om: float, chi2_min: float, a: float, b: float,
                  level: float = 1.0) -> float:
        """Where chi2 rises by `level` above its minimum, on the interval (a, b).

        Returns NaN when the likelihood never rises that much inside the search
        range, which is the honest answer for a parameter the data cannot
        constrain (see the low-redshift sample in the notebook).
        """
        f = lambda x: self.chi2(x) - chi2_min - level
        if f(a) * f(b) > 0:
            return float("nan")
        try:
            return float(brentq(f, a, b))
        except (ValueError, RuntimeError):
            return float("nan")

    def fit(self, bounds: tuple[float, float] = (0.01, 2.0)) -> FitResult:
        """Minimise the profiled chi2 over Om; quote the Delta-chi2 = 1 interval.

        If chi2 never rises by 1 within `bounds`, sigma is reported as inf
        rather than as a truncated number: the parameter is unconstrained by
        this sample.
        """
        result = minimize_scalar(self.chi2, bounds=bounds, method="bounded",
                                 options={"xatol": 1e-9})
        Om = float(result.x)
        chi2_min = float(result.fun)
        lo = self._crossing(Om, chi2_min, bounds[0], Om)
        hi = self._crossing(Om, chi2_min, Om, bounds[1])
        sigma = 0.5 * (hi - lo) if np.isfinite(lo) and np.isfinite(hi) else np.inf
        return FitResult(
            omega_m=Om,
            sigma=sigma,
            sigma_fisher=fisher_sigma(self.chi2, Om),
            m_abs=self.best_fit_m(Om),
            chi2=chi2_min,
            dof=len(self.m) - 2,
            label=self.label,
        )


def fisher_sigma(chi2, x0: float, step: float = 1e-3) -> float:
    """1-sigma error from the curvature of chi2: sigma = 1/sqrt(0.5 d2chi2/dx2).

    Returns inf where the curvature is not positive (a flat direction).
    """
    second = (chi2(x0 + step) - 2.0 * chi2(x0) + chi2(x0 - step)) / step ** 2
    return float(1.0 / np.sqrt(0.5 * second)) if second > 0 else float("inf")


def parametric_bootstrap(lik: SNLikelihood, Om_true: float, n_real: int = 100,
                         seed: int = 2026) -> np.ndarray:
    """Inject correlated noise drawn from N(0, C) and refit, `n_real` times.

    Row-resampling cannot be used here: duplicating a row makes the resampled
    covariance singular.  Drawing noise with the same covariance C instead
    keeps the correlation structure intact.
    """
    rng = np.random.default_rng(seed)
    model = lik.model(Om_true)
    draws = np.empty(n_real)
    for i in range(n_real):
        mock = model + lik.L @ rng.standard_normal(len(model))
        draws[i] = SNLikelihood(lik.z, mock, lik.cov, H0=lik.H0).fit().omega_m
    return draws


def mock_recovery(lik: SNLikelihood, Om_true: float, n_real: int = 60,
                  seed: int = 7) -> tuple[float, float]:
    """Closure test: do we recover an Om we injected ourselves? Returns (mean, std)."""
    draws = parametric_bootstrap(lik, Om_true, n_real=n_real, seed=seed)
    return float(np.mean(draws)), float(np.std(draws, ddof=1))


def tension_in_sigma(a: float, sigma_a: float, b: float, sigma_b: float) -> float:
    """Difference of two measurements in units of their combined uncertainty."""
    return float(abs(a - b) / np.hypot(sigma_a, sigma_b))
