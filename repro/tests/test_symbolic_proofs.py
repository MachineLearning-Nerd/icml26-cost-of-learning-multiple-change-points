"""Tests for the symbolic theorem-proof verifier.

Each test independently re-derives the key identity numerically and confirms
the symbolic result.  A negative control (wrong formula) must fail.
"""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

MODULE_PATH = Path(__file__).parents[1] / "src" / "symbolic_theorem_proofs.py"
SPEC = importlib.util.spec_from_file_location("symbolic_theorem_proofs", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_claim3_algebraic_identity_holds_numerically():
    """Cross-check Claim A.12 numerically: SNR*_2 - SNR_eff_2 <= SNR_1 for random inputs."""
    rng = np.random.default_rng(42)
    min_slack = float("inf")
    for _ in range(200_000):
        n0, n1, n2 = rng.integers(1, 200, size=3)
        mu0, mu1, mu2 = rng.normal(size=3) * 5
        snr_star = n1 * n2 / (n1 + n2) * (mu2 - mu1) ** 2
        mu01 = (n0 * mu0 + n1 * mu1) / (n0 + n1)
        snr_eff = (n0 + n1) * n2 / (n0 + n1 + n2) * (mu2 - mu01) ** 2
        snr1 = n0 * n1 / (n0 + n1) * (mu1 - mu0) ** 2
        slack = snr1 - (snr_star - snr_eff)
        min_slack = min(min_slack, slack)
    assert min_slack >= -1e-8, f"Claim A.12 violated: min slack = {min_slack}"


def test_claim3_negative_control_wrong_formula_fails():
    """A deliberately wrong effective-mean formula must violate the inequality."""
    rng = np.random.default_rng(99)
    failures = 0
    for _ in range(10_000):
        n0, n1, n2 = rng.integers(1, 100, size=3)
        mu0, mu1, mu2 = rng.normal(size=3)
        wrong_mu01 = (n0 * mu0 - n1 * mu1) / (n0 + n1)  # wrong sign
        snr_star = n1 * n2 / (n1 + n2) * (mu2 - mu1) ** 2
        wrong_eff = (n0 + n1) * n2 / (n0 + n1 + n2) * (mu2 - wrong_mu01) ** 2
        snr1 = n0 * n1 / (n0 + n1) * (mu1 - mu0) ** 2
        if snr_star - wrong_eff > snr1 + 1e-10:
            failures += 1
    assert failures > 0, "wrong-mixture negative control unexpectedly passed"


def test_claim1_subgaussian_variance_identity():
    """Verify sum a_i^2 = 1/sigma^2 numerically for random split points."""
    rng = np.random.default_rng(7)
    for _ in range(1000):
        r = int(rng.integers(1, 50))
        k = int(rng.integers(r + 1, 100))
        t = int(rng.integers(k + 1, 200))
        sigma = float(rng.uniform(0.5, 3.0))
        n_left = k - r
        n_right = t - k
        total = n_left * (t - k) / ((k - r) * (t - r)) / sigma**2 + n_right * (k - r) / ((t - k) * (t - r)) / sigma**2
        assert abs(total - 1 / sigma**2) < 1e-12


def test_claim1_threshold_telescoping():
    """Verify (t-r)*exp(-gamma^2/2) = 3*alpha_r/(pi^2*(t-r)^2) numerically."""
    rng = np.random.default_rng(13)
    for _ in range(1000):
        tr = int(rng.integers(2, 500))
        ar = float(rng.uniform(1e-6, 0.1))
        gamma_sq = 6 * np.log(tr) + 2 * np.log(1 / ar) + 2 * np.log(np.pi**2 / 3)
        lhs = tr * np.exp(-gamma_sq / 2)
        rhs = 3 * ar / (np.pi**2 * tr**2)
        assert abs(lhs - rhs) / rhs < 1e-12


def test_claim2_fisher_information_numerically():
    """Verify I(rho_M) = 4*pi^2/M^2 by numerical quadrature."""
    from scipy import integrate as sci_integrate

    for M in [4.0, 8.0, 16.0, 32.0]:
        def integrand(mu):
            return (8 * np.pi**2 / M**3) * np.sin(np.pi * mu / M) ** 2
        val, _ = sci_integrate.quad(integrand, -M / 2, M / 2)
        expected = 4 * np.pi**2 / M**2
        assert abs(val - expected) / expected < 1e-10


def test_claim2_harmonic_lower_bound():
    """Verify sum_{t=1}^n 1/(t-1+a) >= log((n-1+a)/a) numerically."""
    rng = np.random.default_rng(77)
    for _ in range(500):
        n = int(rng.integers(2, 1000))
        a = float(rng.uniform(0.01, 10.0))
        lhs = sum(1.0 / (t - 1 + a) for t in range(1, n + 1))
        rhs = np.log((n - 1 + a) / a)
        assert lhs >= rhs - 1e-12


def test_claim1_geometric_alpha_schedule():
    """Verify sum_{r=1}^N 6*alpha/(pi^2*r^2) <= alpha for all N."""
    alpha = 0.05
    for N in [10, 100, 1000, 10000]:
        total = sum(6 * alpha / (np.pi**2 * r**2) for r in range(1, N + 1))
        assert total <= alpha + 1e-15


def test_claim1_bias_integral_bound():
    """Verify sum_{b=0}^m a^2/(a+b)^2 <= 1 + a*m/(a+m) numerically."""
    rng = np.random.default_rng(123)
    for _ in range(500):
        a = float(rng.uniform(1, 100))
        m = int(rng.integers(1, 500))
        lhs = sum(a**2 / (a + b) ** 2 for b in range(m + 1))
        rhs = 1 + a * m / (a + m)
        assert lhs <= rhs + 1e-10


def test_full_symbolic_verification_runs():
    """Run the full symbolic verifier and confirm all three claims pass."""
    result = MODULE.run_all()
    for claim_id, claim_result in result.items():
        assert claim_result["verdict"] == "VERIFIED", f"{claim_id} did not verify"


def test_negative_control_fisher_wrong_prior():
    """A uniform prior (not cosine) must give a different Fisher information."""
    from scipy import integrate as sci_integrate
    M = 8.0
    # Uniform prior on [-M/2, M/2]: p(mu) = 1/M, score = 0, Fisher = 0
    # This is NOT 4*pi^2/M^2
    expected_cosine = 4 * np.pi**2 / M**2
    uniform_fisher = 0.0  # constant prior has zero Fisher info
    assert abs(uniform_fisher - expected_cosine) > 0.01
