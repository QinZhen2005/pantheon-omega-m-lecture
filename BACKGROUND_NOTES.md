# Background notes

*Post-lecture supplement to `lecture.ipynb`. Written for readers whose background is not
observational cosmology: everything the lecture used but did not have time to unpack.
All numbers quoted here are either computed in the notebook or taken from the references
listed at the end.*

---

## 1. Redshift: what we actually measure

### 1.1 A spectrum is a pattern, not a distance

We never point a telescope at a supernova and read off a distance. We take a **spectrum**:
flux as a function of wavelength. A Type Ia spectrum is a nearly smooth continuum with a
set of **dark lines** cut into it — absorption by atoms in the ejecta and in the host galaxy.

Those lines are not arbitrary. Each one belongs to a known atomic transition, and its
wavelength has been measured in the laboratory to four or five significant figures. The
strong ones in a supernova spectrum are

| line | rest wavelength |
| --- | --- |
| Ca II K | 3933.7 Å |
| Hβ | 4861.3 Å |
| [O III] | 5006.8 Å |
| Hα | 6562.8 Å |

### 1.2 From pattern to number

In a distant object **every line is shifted to a longer wavelength by the same factor**.
That factor is the whole content of "redshift":

```
z = (λ_observed − λ_rest) / λ_rest
```

Nothing else is needed. The lines act as a ruler printed on the spectrum itself, which is
why this measurement is robust: a miscalibrated flux scale moves the continuum, but it does
not move the line *ratios*.

### 1.3 Worked example

If Hα is found at 9845 Å instead of 6563 Å, then

```
z = (9845 − 6563) / 6563 = 0.500
```

A redshift of 0.5 means the pattern was stretched by a factor 1 + z = 1.5, i.e. every
wavelength is 50 per cent longer than in the laboratory.

### 1.4 What z is not

For very nearby galaxies, redshift is dominated by the object's own motion through space,
and `cz` behaves like a Doppler velocity. For cosmological distances it does not. There is
no "speed" at which a z = 2 galaxy is receding in any local sense; the space between us and
it expanded while the light was in flight. The honest statement is:

- **z is a stretch factor**, `1 + z = 1/a`, where `a` is the scale factor at emission;
- **z is a clock**: it tells you *when* the light left;
- **z is not a speed**, once z is more than a few hundredths.

Concretely, for the best-fit model in this notebook (Ωm = 0.327, H0 = 70 km/s/Mpc):

| z | look-back time | age of the Universe then |
| --- | --- | --- |
| 0.5 | 5.0 Gyr | 8.1 Gyr |
| 1.0 | 7.6 Gyr | 5.5 Gyr |
| 2.0 | 10.1 Gyr | 3.1 Gyr |

So "z = 1" and "the light left when the Universe was about 5.5 billion years old" are the
same statement.

### 1.5 Why the horizontal axis is redshift and not distance

Distance requires a cosmological model; redshift does not. The data are (z, m); the model
is a curve in that plane. If we plotted distance on the axis we would have to assume a
cosmology before testing one.

### 1.6 Precision, and why the sample is cut at z = 0.023

Redshifts for this sample come from host-galaxy emission lines and reach a precision of
order 10⁻⁴. That is far better than we need. The problem at low z is not precision but
**peculiar velocity**: a galaxy falls into its cluster at a few hundred km/s, which is
`z ≈ 0.001`. At z = 0.01 that is a 10 per cent contamination of the redshift; at z = 0.2 it
is negligible. Pantheon+ therefore removes everything below z = 0.023 — the 330 supernovae
dropped in the notebook's first cut. This is a standard cut inherited from the
collaboration, not a choice made here.

---

## 2. From flux to a distance

### 2.1 Magnitudes are a logarithmic flux scale

What the detector records is **flux**: photons per second per square centimetre. Astronomers
compress it into magnitudes,

```
m = −2.5 log10(F) + constant
```

so that **five magnitudes correspond to a factor of one hundred in flux**, and a difference
of one magnitude is a factor 2.512. Bright objects have *small* magnitudes. This is why
every axis in the lecture carries the unit "mag": it is a flux, written logarithmically.

### 2.2 Distance modulus

If we know how bright an object is intrinsically (its **absolute magnitude** M), then the
difference between observed and intrinsic brightness is a distance:

```
μ = m − M = 5 log10(d_L / 10 pc)
```

μ is called the **distance modulus**. For example μ = 44.1 corresponds to
d_L ≈ 6.6 Gpc. In the notebook, `cosmology.distance_modulus()` implements the right-hand
side, and the fit compares it with the left-hand side computed from the data.

### 2.3 Luminosity distance, and why there is a (1+z) in it

In a flat universe the luminosity distance is

```
d_L(z) = (1 + z) · (c/H0) · ∫₀^z dz' / E(z'),   E(z) = sqrt(Ωm (1+z)³ + ΩΛ)
```

Two factors, two different effects:

- the integral is **how far the light travelled**, given the expansion history;
- the extra `(1 + z)` accounts for the fact that each photon arrives with less energy and
  arrives less often, both by a factor (1 + z). An object at z = 1 is dimmed by a further
  factor 4 on top of the distance.

The flat assumption (`Ωk = 0`) is exactly what makes this single factor correct. It is
stated as an assumption in the notebook, not derived.

### 2.4 The numbers for this cosmology

| z | comoving distance | luminosity distance | μ [mag] |
| --- | --- | --- | --- |
| 0.5 | 1.87 Gpc | 2.81 Gpc | 42.24 |
| 1.0 | 3.25 Gpc | 6.50 Gpc | 44.07 |
| 2.0 | 5.06 Gpc | 15.19 Gpc | 45.91 |

Note how flat μ is compared with d_L: between z = 1 and z = 2 the distance more than doubles
but μ moves by only 1.8 mag. This is why the fit is sensitive to *shape* and almost blind to
*scale*, which is the subject of section 5.

---

## 3. Type Ia supernovae as standardizable candles

### 3.1 The explosion

A white dwarf is the remnant of a star that has exhausted its fuel: an Earth-sized ball of
carbon and oxygen, held up by electron degeneracy pressure. If it accretes matter from a
companion and approaches the **Chandrasekhar mass, about 1.4 M☉**, electron pressure can no
longer support it. It contracts, ignites carbon fusion, and in about a second burns a
substantial fraction of its mass. Nothing is left.

### 3.2 Why the peak brightness is nearly the same

The explosion is triggered at essentially the same mass, with essentially the same
composition, so the amount of radioactive ⁵⁶Ni produced — and therefore the peak luminosity
— is similar from object to object. Empirically the scatter of uncorrected peak magnitudes
is about 0.3–0.4 mag; the *typical* deviation quoted in the lecture, about 15 per cent in
distance, corresponds to ≈0.3 mag.

### 3.3 The remaining scatter is correctable

Brighter Type Ia supernovae decline more slowly. This width–luminosity relation (Phillips
1993) lets one standardise them: measure the light-curve shape, correct the peak magnitude,
and the scatter drops to roughly 0.10–0.15 mag. Light-curve fitting codes (SALT2 in
Pantheon+) do this and also produce the per-object uncertainties used in this analysis.

After correction, Type Ia supernovae are **standardizable**, not standard. The residual
scatter is not a nuisance to be ignored: it is a real physical dispersion and must appear
in the covariance matrix (section 4).

### 3.4 Dust

Dust absorbs blue light more than red, so a dusty supernova appears both fainter and redder.
The correction uses the observed colour: estimate the extinction from the reddening, subtract
it. Pantheon+ uses a dust model with a prior on the total-to-selective extinction ratio R_V.
Errors in that correction are correlated between supernovae in the same line of sight, which
is one of the sources in section 4.

---

## 4. Where the correlations come from

The covariance matrix is not a technicality. Four physical effects make two supernovae's
errors move together:

1. **Photometric zero points.** Each survey calibrates its flux scale against standards.
   An error in that zero point shifts every supernova from that survey by the same amount.
2. **Colour and dust corrections.** A common extinction law, or a common R_V prior, induces
   a common error.
3. **Host-galaxy subtraction.** How much galaxy light was subtracted from the supernova's
   aperture is a modelling choice applied to many objects at once.
4. **Light-curve fitting.** SALT2 has global parameters (its spectral template, its
   colour law). An error in a global parameter moves many fitted distances coherently.

The fifth, less obvious, one: **the same object measured twice**. In this sample the
largest off-diagonal correlation, |r| = 0.77, is between two entries at the same redshift,
z = 0.037 — the same supernova observed by two different surveys. Their measurements cannot
be independent by construction.

The numerical summary from the notebook: over the ~940 000 pairs, the median |r| is 0.022
(most pairs really are independent), 5 per cent exceed 0.1, and the maximum is 0.77. The
matrix is well conditioned (condition number 4.1 × 10²), so inverting it is numerically safe.

### 4.1 What "whitening" does

With `C = L Lᵀ`, the transformed residual `L⁻¹ (m − model)` has an identity covariance. In
that space, "chi-squared" really is a sum of independent unit-variance terms, and projecting
out the linear parameter M is an ordinary least-squares projection. Without whitening, a
χ² is a number with no statistical meaning.

### 4.2 The 0.72 discrepancy

The table's per-point error column and the square root of the covariance diagonal differ by
a nearly constant factor, median 0.719 (5th–95th percentile 0.710–0.765). A constant factor
is not scatter; it is a bookkeeping difference between two conventions. The documentation
shipped with the data does not state which convention the collaboration intends for which
purpose, and this notebook does not guess. Both are tested, and the χ²/dof arbitrates:

| error source | Ωm | σ(Ωm) | χ²/dof |
| --- | --- | --- | --- |
| covariance diagonal only | 0.3428 | 0.0198 | 0.440 |
| full covariance | 0.3272 | 0.0186 | 0.884 |

For 1369 degrees of freedom, χ²/dof = 0.44 is far outside the range expected from
fluctuations (the 1σ spread is √(2/1369) ≈ 0.038). The diagonal-only fit is therefore not a
conservative approximation; it is a mis-specified error model.

---

## 5. Why H0 is not measured here

Write the model prediction for one supernova:

```
m = M + 5 log10 d_L(z; Ωm, H0) + 25
```

and note that d_L ∝ 1/H0, so

```
m = [M − 5 log10 H0] + 5 log10 D(z; Ωm) + const
```

Only the combination **M − 5 log10 H0** appears. Changing H0 by a factor f shifts every
predicted magnitude by 5 log10 f, which an equal and opposite shift in M absorbs exactly.
This is why the notebook fixes H0 = 70 and fits only (Ωm, M): H0 is not constrained, it is
*defined away*.

The size of the effect: H0 = 70 → 73 moves every point by 5 log10(73/70) = 0.091 mag, at all
redshifts, with no change of shape. The notebook demonstrates this in the appendix
(`Indistinguishable curves: the M–H0 degeneracy`).

To measure H0 one needs an **absolute** calibration — something whose intrinsic luminosity is
known independently of the distance ladder step being tested:

- Cepheid variables (SH0ES);
- water megamasers in NGC 4258;
- the tip of the red giant branch;
- gravitational-wave standard sirens;
- or the inverse distance ladder: combine SNe with BAO and a CMB prior.

### 5.1 The Hubble tension, in one paragraph

Distance-ladder measurements give H0 ≈ 73 km/s/Mpc; the Planck 2018 microwave-background
analysis, within flat ΛCDM, gives 67.4 ± 0.5. The discrepancy is about 5σ and has survived a
decade of scrutiny. This notebook does not address it — by construction, since H0 is fixed —
but the fact that Ωm from supernovae alone agrees with Planck at 0.6σ (see §6 of the
lecture) shows that the *shape* of the expansion history is not where the disagreement lives.

---

## 6. Fifteen questions, short answers

1. **Is redshift a speed?** Only for z ≪ 1, and even then it is a coincidence of the units.
   Cosmologically, z measures how much the Universe expanded while the light travelled.
2. **Cosmological redshift vs Doppler?** Same formula, different cause: motion of the source
   through space, versus expansion of space itself.
3. **Why z and not distance?** Distance needs a model; z is what the spectrograph gives.
4. **Where does 1.4 M☉ come from?** The Chandrasekhar limit: above it, electron degeneracy
   pressure cannot balance gravity for a carbon–oxygen white dwarf.
5. **Why is the peak brightness reproducible?** Same trigger mass, same fuel, so a similar
   amount of ⁵⁶Ni is synthesised.
6. **How is the 15 per cent scatter handled?** With the width–luminosity relation: broader,
   slower-declining light curves are brighter, and the correction is applied before fitting.
7. **How is dust corrected?** From the observed colour (reddening), with a prior on R_V.
   Residual errors are correlated and enter the covariance.
8. **Why cut at z = 0.023?** Below it, peculiar velocities of a few hundred km/s contaminate
   the cosmological redshift.
9. **Why not fit H0?** It is degenerate with M: only M − 5 log10 H0 is measurable.
10. **Then what are you actually measuring?** The shape of the expansion history, i.e. Ωm.
11. **Why is χ²/dof slightly below 1?** Each light curve was fitted before entering the table,
    so the quoted per-object errors are mildly conservative.
12. **Why is χ²/dof = 0.44 a problem, if 0.88 is fine?** Because 0.44 means the error budget is
    too large by a factor √2, i.e. the fit is being told each point is worth twice what it is.
13. **Is the covariance file's row order really the table's row order?** It is an assumption;
    the evidence is indirect (χ²/dof ≈ 0.9 and a sensible residual pattern). A wrong ordering
    would inflate χ², not deflate it.
14. **Do you need MCMC?** Not here: with one parameter the profile likelihood is exact. MCMC
    becomes necessary for models with several correlated parameters (e.g. w0–wa).
15. **What would break this analysis?** A wrong redshift, a wrong row ordering in the
    covariance, or an unmodelled systematic shared across surveys. The last one is the
    realistic worry, and it is why the full covariance, not the diagonal, is used.

---

## 7. Glossary

| term | meaning |
| --- | --- |
| redshift z | fractional stretch of wavelengths, `1 + z = 1/a` |
| scale factor a | relative size of the Universe, a = 1 today |
| flux | energy per unit area per unit time |
| magnitude | −2.5 log10(flux) + constant; 5 mag = factor 100 |
| distance modulus μ | m − M, i.e. distance in magnitudes |
| standard candle | object of known intrinsic luminosity |
| standardizable candle | object whose luminosity can be corrected to a common value |
| peculiar velocity | a galaxy's own motion, on top of expansion |
| covariance matrix C | expected product of errors for every pair of measurements |
| whitening | transforming by L⁻¹ so that errors become unit variance and independent |
| profile likelihood | χ² minimised over nuisance parameters at each value of the parameter of interest |
| degrees of freedom | data points minus fitted parameters (1371 − 2 = 1369) |
| bootstrap | resampling to estimate an uncertainty without assuming a likelihood shape |

---

## 8. Further reading

- **Phillips, M. M. 1993**, *ApJ* 413, L105 — the width–luminosity relation.
- **Riess, A. G. et al. 1998**, *AJ* 116, 1009 — discovery of acceleration (High-z Team).
- **Perlmutter, S. et al. 1999**, *ApJ* 517, 565 — discovery of acceleration (Supernova
  Cosmology Project).
- **Guy, J. et al. 2007**, *A&A* 466, 11 — SALT2 light-curve fitting.
- **Scolnic, D. et al. 2018**, *ApJ* 859, 101 — the original Pantheon sample and its
  covariance treatment.
- **Brout, D. et al. 2022**, *ApJ* 938, 110 — Pantheon+ cosmological constraints;
  Ωm = 0.334 ± 0.018 for flat ΛCDM from SNe alone.
- **Planck Collaboration 2020**, *A&A* 641, A6 — Ωm = 0.3153 ± 0.0073,
  H0 = 67.4 ± 0.5.
- **Hogg, D. W. 1999**, arXiv:astro-ph/9905116 — *Distance measures in cosmology*; the
  clearest 20 pages on d_L, d_C, and the (1 + z) factors.

---

*Where each claim can be checked in the notebook: §1–2 for redshift and distances, §3 for the
sample cuts, §4.2 for the covariance, §4.4 for the fit and the diagonal-only comparison, and the
appendix for the M–H0 degeneracy.*
