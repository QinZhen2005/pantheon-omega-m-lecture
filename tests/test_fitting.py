"""Tests for the likelihood: analytic profiling, uncertainty routes, closure."""

import numpy as np
import pytest
from scipy.optimize import minimize

from src.cosmology import FlatLCDM
from src.fitting import SNLikelihood, parametric_bootstrap, tension_in_sigma


def make_mock(Om_true: float = 0.35, n: int = 120, sigma: float = 0.15, seed: int = 1):
    """A noiseless-then-noisy Hubble diagram with independent Gaussian errors."""
    rng = np.random.default_rng(seed)
    z = np.sort(rng.uniform(0.02, 1.5, n))
    model = FlatLCDM(Om=Om_true, H0=70.0, z_max=1.6).distance_modulus(z) - 19.3
    m = model + sigma * rng.standard_normal(n)
    return z, m, np.diag(np.full(n, sigma**2))


def test_profile_reproduces_two_parameter_optimisation():
    """The analytic profile must equal a brute-force 2-D minimisation over (Om, M)."""
    z, m, cov = make_mock()
    lik = SNLikelihood(z, m, cov)
    fit = lik.fit()

    def chi2_both(theta):
        Om, M = theta
        model = FlatLCDM(Om=Om, H0=70.0, z_max=1.6).distance_modulus(z) + M
        r = m - model
        return float(r @ np.linalg.solve(cov, r))

    brute = minimize(chi2_both, x0=[0.3, -19.0], method="Nelder-Mead",
                     options={"xatol": 1e-10, "fatol": 1e-10, "maxiter": 20000})
    np.testing.assert_allclose(fit.omega_m, brute.x[0], rtol=2e-3)
    np.testing.assert_allclose(lik.best_fit_m(fit.omega_m), brute.x[1], atol=2e-3)
    np.testing.assert_allclose(fit.chi2, brute.fun, rtol=1e-4)


def test_chi2_matches_explicit_matrix_inverse():
    """Whitened chi2 == r^T C^-1 r at the profiled M, up to the constant term."""
    z, m, cov = make_mock()
    lik = SNLikelihood(z, m, cov)
    Om = 0.35
    M = lik.best_fit_m(Om)
    r = m - lik.model(Om) - M
    np.testing.assert_allclose(lik.chi2(Om), float(r @ np.linalg.solve(cov, r)), rtol=1e-10)


def test_recovery_of_known_matter_density():
    """Closure: an injected Omega_m comes back within a few sigma."""
    z, m, cov = make_mock(Om_true=0.4)
    fit = SNLikelihood(z, m, cov).fit()
    assert abs(fit.omega_m - 0.4) < 4 * fit.sigma


def test_fisher_and_delta_chi2_agree():
    """Two independent error estimates must agree on a well-behaved likelihood."""
    z, m, cov = make_mock()
    fit = SNLikelihood(z, m, cov).fit()
    np.testing.assert_allclose(fit.sigma, fit.sigma_fisher, rtol=0.05)


def test_pure_common_mode_is_absorbed_by_M():
    """A rank-1 common-mode error lives entirely in the M direction: sigma(Om) must not move.

    This is the algebraic face of the M-H0 degeneracy: only the *shape* of the
    residuals constrains Omega_m, and a common mode has no shape.
    """
    z, m, cov = make_mock(n=150, sigma=0.12)
    n = len(z)
    cov_corr = cov + 0.10**2 * np.ones((n, n))
    fit_diag = SNLikelihood(z, m, cov).fit()
    fit_corr = SNLikelihood(z, m, cov_corr, label="common mode").fit()
    np.testing.assert_allclose(fit_corr.omega_m, fit_diag.omega_m, atol=1e-4)
    np.testing.assert_allclose(fit_corr.sigma, fit_diag.sigma, rtol=2e-3)


def test_chi2_per_dof_is_near_one_for_correct_errors():
    """With the true noise level, chi2/dof must be ~1 -- the test the diagonal column failed on real data."""
    z, m, cov = make_mock(n=300)
    fit = SNLikelihood(z, m, cov).fit()
    assert 0.75 < fit.chi2_per_dof < 1.3


def test_parametric_bootstrap_returns_requested_number():
    z, m, cov = make_mock(n=80)
    lik = SNLikelihood(z, m, cov)
    draws = parametric_bootstrap(lik, 0.35, n_real=25, seed=3)
    assert draws.shape == (25,)
    assert np.all((draws > 0.0) & (draws < 1.0))
    assert abs(np.mean(draws) - 0.35) < 0.05


@pytest.mark.parametrize("a,b,expected", [(0.0, 1.0, 1.0 / np.sqrt(2)), (1.0, 1.0, 0.0)])
def test_tension_arithmetic(a, b, expected):
    np.testing.assert_allclose(tension_in_sigma(a, 1.0, b, 1.0), expected, atol=1e-12)
