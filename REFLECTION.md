# Reflection

*One page, as required by the assignment.*

## What reproduced

The headline number came out where it should. Fitting 1,371 supernovae (z > 0.023, calibrators removed) with the full 1371×1371 STAT+SYS covariance and *M* profiled out gives

**Ω<sub>m</sub> = 0.327 ± 0.019**, χ²/dof = 0.884,

against 0.334 ± 0.018 from Brout et al. (2022) — a pull of 0.26σ — and 0.3153 ± 0.0073 from Planck (0.60σ). Three independent checks behaved as designed: the grid integral matches adaptive quadrature to 1.4×10⁻⁶, the Ω<sub>m</sub> = 1 integral reproduces the Einstein–de Sitter closed form to 10⁻⁶, and injecting Ω<sub>m</sub> = 0.30 into 60 mock catalogues built from the real covariance returns 0.3008 ± 0.0180, i.e. a bias of 0.04σ. The fitted absolute magnitude, −19.36, is the known zero point of the SN Ia scale, which it has to be — *M* is nothing else.

The most convincing single check was not planned as one: refitting with only the diagonal errors produced χ²/dof = 0.44. A χ² that low is the signature of an over-stated error budget, and it turned a housekeeping step (which error column do I trust?) into the pedagogical centre of section 4.

## What did not reproduce, and what I could not explain

* **The uncertainty is slightly larger than published** (0.0186 vs 0.018). The published analysis marginalises over systematic eigenmodes and includes the SH0ES-calibrated distance ladder; I fix *H*<sub>0</sub> = 70 and free *M*. The two are *not* the same fit, and the notebook says so in section 6 rather than claiming a reproduction it did not earn.
* **The per-point column and the covariance matrix disagree by a constant factor of about 0.72 in sigma.** I could not find, in the release documentation I read, an explanation that accounts for the factor exactly; the column may include an extra scatter term, or the two files may belong to slightly different releases. What I *could* do is arbitrate empirically: the matrix returns χ²/dof ≈ 0.9 and the column ≈ 0.44, so the matrix is the object the likelihood should use. The discrepancy is printed in the notebook as a permanent warning rather than swept away. If the instructor knows the intended convention, this is the first thing I would correct.
* **The row ordering of the covariance file versus the table is an assumption.** A mismatched permutation would still produce a plausible-looking fit with a *wrong* error bar, and no plot would reveal it. The χ²/dof ≈ 0.9 result is strong circumstantial evidence that the ordering is right, but it is evidence, not proof.
* **The very low-redshift points are visibly scattered** (peculiar velocities), and the cut at z = 0.023 is a blunt instrument: it removes 330 rows, including 77 legitimate calibrators that a proper analysis would keep in a different role.

## What I would change

1. **Break the *M*–*H*<sub>0</sub> degeneracy properly**, by adding the SH0ES host distances and quoting an *H*<sub>0</sub>. That is one extra covariance block and would turn the lecture's "we cannot measure *H*<sub>0</sub>" into the actual measurement.
2. **Add BAO.** One extra likelihood would show the audience what an independent probe buys, and would let section 6 discuss the tension quantitatively instead of qualitatively.
3. **Replace Δχ²=1 with an MCMC** — not because the profile is wrong (the bootstrap agrees to 3 %), but because students will meet MCMC everywhere else and the comparison is instructive.
4. **Jackknife by survey.** The correlation structure is survey-blocked; dropping one survey at a time is the cheapest way to see whether any single calibration drives Ω<sub>m</sub>.
5. **Cache the distance integral on a shared grid** rather than rebuilding it per Ω<sub>m</sub>; runtime is 70 s now, and half of it is redundant interpolation. Worth doing if the notebook is ever extended to a 2-parameter dark-energy fit.

## What I would keep

The predict-then-run prompts and the negative control (diagonal-only fit). The first makes the audience commit to a number before the code overturns it; the second is the only place in the lecture where a *wrong* analysis is run on purpose, and it is the part I would expect people to remember a month later.
