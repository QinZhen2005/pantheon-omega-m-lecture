# From 1,371 supernovae to Ω<sub>m</sub> — a one-hour notebook lecture

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/QinZhen2005/pantheon-omega-m-lecture/blob/main/lecture.ipynb)

**Course:** Scientific Programming for Physics · **Assignment:** Final Assignment — One-Hour Notebook Lecture · **Route:** B (experimental data processing)

**Deliverable:** a single Jupyter notebook that teaches how the matter density of the Universe is measured from Type Ia supernovae, and performs that measurement live on the public Pantheon+ dataset — downloading, checking, cleaning, fitting and verifying the real data in front of the audience.

---

## Summary

The lecture takes the 1,701 light curves of the Pantheon+ supernova sample and extracts one number from them: the matter density Ω<sub>m</sub> of a flat ΛCDM universe. Along the way it builds, step by step, the machinery that any real data analysis needs — a checksum-verified download, a physically motivated sample cut, a 1371×1371 covariance matrix that is *actually used*, a whitened χ², an analytic marginalisation of the nuisance parameter, a profile-likelihood error bar, and four independent verification tests (grid versus adaptive quadrature, a closed-form Einstein–de Sitter solution, a closure test on injected mock data, and a check that the low-redshift data alone cannot measure Ω<sub>m</sub>).

Measured result (reproduced by the notebook on every run):

| quantity | value | reference |
|---|---|---|
| Ω<sub>m</sub> (flat ΛCDM, *M* marginalised) | **0.327 ± 0.019** | Pantheon+ 0.334 ± 0.018 (Brout+22) · Planck 0.3153 ± 0.0073 |
| χ²/dof | 0.884 (1369 dof) | — |
| fitted *M*<sub>B</sub> | −19.36 mag | literature ≈ −19.3 |
| total runtime | ≈ 70–90 s on a free Colab CPU | limit: 10 min |

The interesting pedagogical result is the **negative control**: refitting with only the diagonal errors gives χ²/dof = 0.44. A χ² far below its expectation is not a better fit, it is a mis-stated error budget — and it is the reason the notebook insists on the covariance matrix rather than a column of error bars.

![Hubble diagram](figures/fig01_hubble_diagram.png)

---

## Repository layout

```
lecture.ipynb              the lecture: slides + laboratory, outputs cleared, runs with "Run all"
lecture_executed.html      the same notebook with all outputs (backup for the live session, readable without Python)
solutions.ipynb            worked solutions to the three audience exercises
src/io.py                  checksum-verified download, table and covariance loading, sample cuts
src/cosmology.py           flat ΛCDM E(z), comoving/luminosity distance, distance modulus
src/fitting.py             whitened χ², analytic profile over M, fits, Δχ² errors, bootstrap, closure tests
src/plotting.py            projector-readable matplotlib style (font ≥ 14 pt)
tests/                     pytest suite mirroring the notebook's automated checks
data/Pantheon+SH0ES.dat    the release table, unmodified (0.58 MB, SHA-256 checked)
data/reference_values.csv  published values used for comparison, each with its citation
figures/                   two key figures exported for this README
SPEAKER_NOTES.md           block-by-block script, timing, and prepared answers to likely questions
BACKGROUND_NOTES.md        post-lecture supplement: how redshift is measured, where distances come from,
                           why the correlations are physical, and why H0 cannot be measured here
REFLECTION.md              one page: what reproduced, what did not, what I would change
SUBMISSION_GUIDE.md        step-by-step submission checklist (Chinese)
```

The 33 MB covariance matrix is **not** committed; it is downloaded once from the official release and verified against a SHA-256 digest recorded in `src/io.py`, then cached in `cache/`. If the network is unavailable the notebook falls back to diagonal errors, prints a loud warning, and still runs end to end.

---

## How to run

**On Colab (the way the instructor will test it).** Open the badge above, then *Runtime → Run all*. Nothing has to be installed or uploaded: the notebook installs nothing that Colab lacks, downloads the covariance matrix, and caches it for the session. Expected runtime ≈ 70–90 s.

**Locally.**

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter lab lecture.ipynb          # then: Run All
pytest -q                          # 25 tests, ~2 s
```

**From a bare Colab tab** (notebook uploaded on its own, no `src/`, no `data/`): the third cell walks up the directory tree and, failing that, clones this repository into `/content` using the `REPO_URL` constant at the top of that cell. Set that constant to the final repository URL before submitting.

---

## Structure and timing (60 minutes)

| # | Block | min | Content |
|---|-------|-----|---------|
| 0 | Title, objectives, roadmap | 3 | four measurable learning objectives, source citation, Colab badge |
| 1 | Motivation | 5 | why a magnitude–redshift diagram is a cosmological measurement; the Hubble tension in one paragraph |
| 2 | Physics background | 10 | FLRW, E(z), d<sub>L</sub> integral, distance modulus, units, the low-z Hubble law, the M–H<sub>0</sub> degeneracy |
| 3 | Data or model setup | 5 | checksum-verified acquisition, columns and units, raw plots, the two sample cuts |
| 4 | Method and processing | 12 | covariance → whitening → analytic profile of M → fit → residuals → diagonal-vs-full control |
| 5 | Verification | 5 | convergence, closed-form solution, closure test, bootstrap, degenerate low-z direction, 7 asserts |
| 6 | Main result vs source | 5 | pulls against Pantheon+ and Planck, honest table of what matches and what does not |
| 7 | Audience exercise | 10 | easy / medium / stretch tasks, hidden solutions |
| 8 | Summary and questions | 5 | takeaways, limitations, further reading, Q&A |

Sections 3–6 (27 min) are the required ≥ 25 min of real computational work on the approved source.

Four **predict-then-run** prompts (sections 1, 2, 3, 4) ask the audience to commit to an answer before the cell is executed. Every Python technique is introduced with a one-sentence justification of *why that tool here*, and the five core techniques the proposal relies on are marked in the code with `# Technique:` comments:

1. `pandas` for named, masked tabular data;
2. `numpy` vectorisation and broadcasting (a redshift grid instead of a Python loop over 1,371 objects);
3. `scipy.integrate.quad` for reference values, `numpy` cumulative trapezoid + `np.interp` for the hot path;
4. `scipy.linalg.cholesky` + `solve_triangular` for whitening a non-diagonal covariance;
5. `scipy.optimize` (`minimize_scalar`, `brentq`) plus `dataclasses`/`functools.lru_cache` for a cached, typed likelihood object.

---

## Reproducibility checklist

| requirement | where |
|---|---|
| runs on a fresh free-tier Colab with *Run all*, no manual steps | whole notebook; third cell locates `src/` or clones the repo |
| total runtime under 10 min | ≈ 80 s measured on this machine; the reproducibility stamp prints it |
| dependencies pinned, install cell at the top | `requirements.txt`; first cell installs only if the runtime is behind |
| all randomness seeded | `SEED = 2026`, `np.random.default_rng(seed)` everywhere |
| no absolute paths, no local-only files | `pathlib` throughout; data by repo file or verified URL |
| ≥ 3 automated checks, mirrored as pytest | 7 asserts in the notebook, 25 tests in `tests/` |
| helpers documented with docstrings and type hints | every function in `src/` |
| ≥ 5 Python techniques marked | `# Technique:` comments |
| every figure titled, axes labelled with units, legends | all figures |
| outputs cleared in `lecture.ipynb`, full outputs in HTML | build process; both files in this repo |
| README with summary, badge, how to run, citations, licences | this file |
| AI-assistant use declared | below |

---

## Data, citations and licences

**Data.** Pantheon+ Data Release (public): <https://github.com/PantheonPlusSH0ES/DataRelease>. The table `data/Pantheon+SH0ES.dat` is redistributed here unmodified, with its SHA-256 digest in `src/io.py`; the covariance matrix is downloaded from the same release at run time, also digest-checked.

> Scolnic, D. et al. 2022, *The Pantheon+ Analysis: The Full Data Set and Light-Curve Release*, ApJ **938**, 113.
> Brout, D. et al. 2022, *The Pantheon+ Analysis: Cosmological Constraints*, ApJ **938**, 110.
> Planck Collaboration 2020, *Planck 2018 results VI: Cosmological parameters*, A&A **641**, A6.
> Hogg, D. W. 1999, *Distance measures in cosmology*, arXiv:astro-ph/9905116.

**Code licence.** MIT — see `LICENSE`. No code was copied from another project; the likelihood and the profile are derived and written here. The Pantheon+ data remain under the collaboration's own terms, cited above.

---

## AI-assistant use (declared as required)

An AI assistant (**Doubao / 豆包**, ByteDance) was used in preparing this submission, in the following specific ways:

* **Narrative text and slide structure** (§0–§8 markdown): drafted with the assistant, then checked line by line against the sources cited in the notebook.
* **Code drafting**: the first versions of `src/io.py`, `src/cosmology.py`, `src/fitting.py`, the pytest suite and most notebook code cells were drafted with the assistant; the analytic profile over *M*, the whitening scheme and the four verification tests were derived jointly and verified numerically (see `REFLECTION.md`).
* **Debugging**: the Cholesky/brentq failure modes on the unconstrained low-redshift sample and the "pandas vs covariance" inconsistency were diagnosed with the assistant.
* **Not executed by the assistant**: the live lecture, the Q&A, and the final review of every claim against the papers.

All numbers in the notebook are produced by running the code; none were typed in. Published reference values are read from `data/reference_values.csv` with their citations. Any remaining error is mine.
