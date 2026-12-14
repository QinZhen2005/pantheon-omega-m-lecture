# Speaker notes — live delivery (60 minutes)

Working document for the presenter, not part of the notebook. Times are cumulative; the notebook section headings carry the same minutes.

**Before you start (T−10 min).**
1. Colab notebook open, *Run all* already done once (so the 33 MB covariance is cached), then *Run all* again — it takes ≈ 70 s and proves the runtime is alive.
2. `lecture_executed.html` open in a second browser tab (backup).
3. The Colab link in the chat, with a one-line instruction: "*File → Save a copy in Drive, then Run all*". Do not make people clone anything.
4. Font size in the browser at 125 % — the figures are drawn at ≥ 14 pt but projector zoom is never what you expect.
5. Have the numbers you will quote in front of you: **Ω<sub>m</sub> = 0.327 ± 0.019, χ²/dof = 0.884, M = −19.36**.

---

## 0. Title, objectives, roadmap — 3 min (T+0 → 3)

Do **not** read the objectives aloud; say what the hour buys them: "*by the end you will have watched a number come out of 1,701 measurements, and you will know which parts of that sentence are physics and which are code.*" Point at the roadmap table, say the exercise is at minute 45, and move on.

Run the setup cells (2 clicks) while talking: "*these are the pinned environment and the path logic; nothing to see.*"

## 1. Motivation — 5 min (T+3 → 8)

Hook: 1998, two teams, supernovae fainter than expected, acceleration. Then the ruler: a Type Ia supernova is a Chandrasekhar-mass explosion, so its peak luminosity is standardisable to about 0.15 mag — 7 % in distance.

Show the raw Hubble diagram (cell 4). Let it sit for ten seconds: 1,701 points spanning five decades in flux.

**Predict #1 (30 s).** "*How precise is one point — 0.05, 0.2 or 1 mag?*" Take two answers, then run the summary cell: 0.20 mag per point, the cloud spans 12 mag, so per point the signal is ~50× the noise; and a few per cent of the points have errors up to 1.5 mag, which is why we weight.

Transition: "*Now, what curve are we actually fitting?*"

## 2. Physics background — 10 min (T+8 → 18)

Write $E(z)$ and the $d_L$ integral on the board **while** the slide is up; do not read them off. Three things must be said explicitly:

* mass conservation gives $(1+z)^3$; the constant term is why $\Lambda$ is different;
* $d_L = (1+z)D_C$ only because the universe is flat today — flag the assumption;
* the distance modulus is just flux, logarithmically.

Run the `quad` cell: $z = 1$ → $d_L$ ≈ 6,608 Mpc, μ ≈ 44.1. Then the vectorised version: same numbers, a thousand times cheaper. Say the technique sentence out loud: "*quad for truth, a grid for speed, and section 5 proves they agree.*"

Low-$z$ plot: the Hubble law drifts by 0.08 mag already at $z = 0.05$ — so nearby SNe cannot see $\Omega_m$, only the zero point.

**Predict #2 (30 s).** "*Move $H_0$ from 70 to 73: how much does $\mu(z=0.5)$ move, and can the data tell?*" Then the cell: +0.091 mag, exactly $5\log_{10}(73/70)$, absorbed by $M$. This is the single most important sentence of the hour: **supernovae measure shape, not scale.** Write "$M \leftrightarrow H_0$" on the board and leave it there.

## 3. Data or model setup — 5 min (T+18 → 23)

Columns and units: one slide, 20 seconds. Then the download cell — point out the SHA-256 check: "*33 MB, and if one byte is wrong this refuses to run. A truncated covariance file would corrupt the error bar and no plot would show it.*"

Raw plots (30 s): the redshift distribution peaks low, the errors peak at 0.2.

**Predict #3 (30 s).** "*1,701 light curves — how many survive z > 0.023 and the calibrator cut: 1,300, 1,550, 1,650?*" Run it: 1,371. Explain *why* each row goes: peculiar velocities below 0.023; calibrators are the ladder, not the cosmology.

## 4. Method and processing — 12 min (T+23 → 35)

Six steps on the board: select → covariance → whiten → profile → minimise → residuals.

**4.1 (1 min).** The cut plot: grey dots at the bottom left. One sentence, move on.

**4.2 (3 min).** This is the part people get wrong in their own work, so slow down.

* Cholesky succeeds ⇒ the matrix *is* a covariance. One line, real test.
* The correlation figure is symlog on purpose: most pairs ~0, 5 % above 0.1, largest 0.77. "*Shared calibration is not noise you can average away.*"
* The ratio histogram (0.72) — say plainly: "*two files, two error estimates, they disagree; I do not know which one the collaboration intended, so I will let the data arbitrate in five minutes.*" Do not hide this; it is the most honest minute of the lecture.

**4.3 (2 min).** The algebra of profiling. Say it as a projection: "*whitened residuals, minus their component along the $M$ direction.*" Do the four-line derivation; the code cell is then trivial.

**4.4 (4 min).** Run the fit — the single most important output line. Then the Δχ² curve: "*one parameter, one curve; the shaded band **is** the error bar.*" Note that Fisher and Δχ² agree to four decimals: that is what a well-behaved likelihood looks like.

Hubble diagram + residuals: residuals flat, rms 0.148 mag, pulls 0.92.

**The negative control (2 min).** **Predict #4 (20 s).** "*Throw away the off-diagonals: what changes — the value, the error, or χ²/dof?*" Then run: value moves 0.016, χ²/dof collapses 0.884 → 0.440. "*A fit that looks too good is a mis-stated fit.*" This is the exam question; make sure the room is with you.

## 5. Verification — 5 min (T+35 → 40)

Four tests, one sentence each, no dwelling:

1. convergence table (2.3e-3 → 1.4e-6 as the grid refines);
2. Einstein–de Sitter closed form, 10⁻⁶;
3. closure: injected 0.300 → 0.3008 ± 0.0180 — "*we recover what we put in, to 0.04σ*";
4. low-$z$ only: σ = unconstrained, while the value drifts to 0.16 — "*not wrong, just empty: the curve is flat, and an honest code says so instead of printing a number.*"

Bootstrap vs Δχ²: 0.0192 vs 0.0186, ratio 1.03 — the error bar is not an artefact of the method.

Finish with "7 automated checks passed" on screen, and mention `pytest -q` → 25 tests.

## 6. Main result vs source — 5 min (T+40 → 45)

Put the comparison table up and read it slowly: 0.327 ± 0.019 vs 0.334 ± 0.018 (0.26σ) and 0.3153 ± 0.0073 (0.60σ). Say what agreement *means* here: same data and model as Pantheon+ (so agreement is expected, and the residual difference measures how much machinery we left out), but *independent* data from Planck (so agreement is a real success of the model).

Then the *M*–$H_0$ slide: refit at $H_0 = 73$ → Ω<sub>m</sub> identical to five decimals, *M* shifts by exactly 0.091. "*This is why I never quoted an $H_0$ today.*"

Close with the honest column of the table: what differs and by how much. Then hand over to the exercise.

## 7. Audience exercise — 10 min (T+45 → 55)

Instructions in 60 seconds, then get out of the way. Circulate.

* Easy (3 min): change `OM_LIST`, describe the tilt. Most frequent question: "*which way is up?*" Answer: larger Ω<sub>m</sub> ⇒ more distance at high z ⇒ model line higher ⇒ residuals negative at high z.
* Medium (4 min): the loop is three lines; the trap is the empty bin → `np.nan`.
* Stretch (3 min): they will compute `np.std(draws, ddof=1)` and discover 1.03. Ask the follow-up: "*would you trust this at N = 20?*"

Bring the room back with the medium solution on screen, and one sentence on the stretch: "*the bootstrap and the curvature agree because this problem is nearly linear; that is exactly when you should not need the expensive method.*"

## 8. Summary and questions — 5 min (T+55 → 60)

Four takeaways, one slide, 90 seconds. Then the limitations slide — do not skip it, it is where the marks for "appropriate depth" live.

Leave the reproducibility stamp on screen during Q&A: it shows the data digest, N, the result, χ²/dof and the runtime. It answers half the questions before they are asked.

---

## Prepared answers

**"Why not just use the diagonal errors? Everyone does."** Two minutes ago we did, and χ²/dof went to 0.44. If your errors are right, χ²/dof is 1; when it is 0.44 you have told the fitter that every point is worth twice what it is worth, and every error bar you quote afterwards is wrong by the same factor.

**"Why profile *M* instead of fitting it?"** Because it enters linearly, so the marginalisation is exact and costs nothing. A two-parameter optimiser would give the same answer more slowly, and would hide the fact that the error bar on Ω<sub>m</sub> already has *M* marginalised.

**"But is Ω<sub>m</sub> really insensitive to $H_0$?"** To the *assumed* $H_0$, yes — exactly, because $5\log_{10}H_0$ is a constant added to every μ. What the data constrain is the shape. To *measure* $H_0$ you need an absolute calibration: Cepheids, masers, or the tip of the red giant branch.

**"What if dark energy is not a constant?"** Then $E(z)$ gains a $(1+z)^{3(1+w)}$ term and the fit becomes two-dimensional; with this sample $w = -0.90 \pm 0.14$ (Brout+22). The machinery does not change — one more column in the model function.

**"Why 0.023?"** Below that, a 300 km s⁻¹ peculiar velocity is a large fraction of $cz$: the redshift stops being a distance. It is the standard Pantheon+ cut, not a choice of mine.

**"Doesn't the sample overlap with the calibrators?"** We remove them (`IS_CALIBRATOR == 1`, 77 rows) precisely to avoid counting the same object twice and to avoid importing an $H_0$ prior we are not fitting.

**"Is χ²/dof = 0.884 a problem?"** It is slightly below 1, which is expected: each supernova also had light-curve parameters fitted before it entered our table, so the effective number of degrees of freedom is smaller than $N-2$. It is *not* the 0.44 of the diagonal fit — that one is a factor-two error.

**"Why not MCMC?"** The profile is exact here, so MCMC would only add sampling noise. It becomes necessary for correlated multi-parameter models such as $w_0 w_a$ — and it is the next thing I would add.

**"What would you do with more time?"** Three things: SH0ES host distances to break the $M$–$H_0$ degeneracy; BAO as an independent probe; jackknife by survey, because the correlation structure is survey-blocked.

## If something breaks

* Kernel dies or Colab disconnects → switch to `lecture_executed.html`, keep scrolling and talking. The assignment says a failed live run with a working backup is not penalised.
* Covariance download fails → the notebook falls back to diagonal errors with a printed warning; narrate it as the failure mode it is, and use the HTML for the full-covariance numbers.
* Someone asks something you do not know → "*I do not know; the notebook would need X to answer that*" is a complete answer, and it is the one that scores.
