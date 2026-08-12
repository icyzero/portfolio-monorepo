# CASA/ALMA Radio Interferometry Analysis

Hands-on exploration of radio interferometric imaging using CASA 
(Common Astronomy Software Applications) on public ALMA Science 
Verification data (TW Hya, Band 7). Companion project to 
radio-telescope-simulator, focused on standard astronomical software 
workflows and public archival data rather than custom hardware pipelines.
-----------------------------------------------------------------------------

Day 1 (08/05)

**Environment**
- Confirmed casatools/casatasks and matplotlib working correctly in a 
  WSL2 Ubuntu + Python 3.11 venv (`casa_env`)
- Installed the Remote-WSL extension in VS Code

**Data**
- ALMA Science Verification data, TW Hya (Band 7, ~372.5 GHz), the 
  calibrated MS used in CASA's official "First Look" tutorial
- Download: `https://bulk.cv.nrao.edu/almadata/public/casaguides/FirstLook_TWHya_Band7_6.6.1/twhya_calibrated.ms.tar` (416MB)
- Saved to: `~/casa-alma-analysis/data/twhya_calibrated.ms`

**Step 1 — Running `listobs()`**
- 5 fields (nfields); the actual targets are TW Hya (field 5), the phase 
  calibrator (J1037-295), the flux calibrator (Ceres), and additional 
  calibrators (J0522-364, 3C279)
- Identified the phase-referencing pattern: TW Hya scans and calibrator 
  scans alternate scan-by-scan

**Step 2 — Inspecting details with `msmetadata`**
- 26 antennas → number of baselines = 26×25/2 = 325
- Frequency: 372.53–372.77 GHz (ALMA Band 7), 384 channels, ~234 MHz 
  bandwidth
- Investigated why `fieldnames()` lists TW Hya twice: field ID 4 is an 
  empty placeholder (no actual data), while field ID 5 holds the real 
  observation (44,772 rows)

**Step 3 — Visualizing UV coverage**
- Read the UVW columns directly via `casatools.table` instead of 
  `casaplotms`, plotting with matplotlib (avoids GUI dependency issues 
  under WSL, keeps the computation transparent)
- Filtered to field 5 (TW Hya) only; plotted both (u,v) and its conjugate 
  (-u,-v)
- Result: a classic earth-rotation synthesis pattern — spiral-shaped 
  baseline distribution
- Script: `~/casa-alma-analysis/uv_coverage.py`, output: `uv_coverage.png`

**Key concepts observed**
- Sparse coverage near the UV plane origin → possible loss of 
  large-scale structure (missing flux)
- Sparse coverage at the outer edge → linked to the angular resolution 
  limit

Day 2 (8/6): Dirty Beam & Dirty Image — From First Principles

- Gridded UV coverage (512×512, nearest-neighbor, wavelength-normalized 
  at λ=0.805mm) onto a sampling function; only 2.25% of cells populated 
  (5892/262144), quantifying the sparsity of 26-antenna (325-baseline) 
  coverage.
- Computed the Dirty Beam via inverse FFT of the sampling function. 
  Observed speckle-like sidelobes (rather than textbook concentric rings) 
  directly attributable to sparse, irregular baseline sampling — 
  connecting yesterday's spiral UV coverage structure to today's 
  diagonal-streak PSF pattern.
- Computed the Dirty Image by gridding flagged/averaged visibility data 
  (DATA + FLAG columns, channel/polarization-averaged) onto the same 
  grid, applying conjugate symmetry to ensure a real-valued result, and 
  inverse-FFT-ing.
- Result: a clear central point source (TW Hya) surrounded by diffuse 
  artifacts, confirmed to be the dirty beam's sidelobes convolved with 
  the true source — not additional real structure.
- **Core relationship internalized by direct implementation**: 
  Dirty Image = True Sky Brightness ⊛ Dirty Beam (PSF). This is the 
  reason CLEAN exists — to deconvolve out the sidelobe contribution.

Day 3 (08/07): tclean Imaging & Systematic Residual Investigation

**Step 0 — Cell size calculation**
- Max baseline 344.3m → 427,774λ → beam FWHM ≈ 0.588 arcsec → 
  cell = 0.1177 arcsec

**Step 1 — Validating the manual pipeline against tclean(niter=0)**
- Compared `tclean_dirty.image` (niter=0) against yesterday's manual 
  `dirty_image_manual.npy`. Central source position and background 
  speckle pattern agree qualitatively — the manual from-scratch pipeline 
  is validated against the standard tool.

**Step 2 — CLEAN iterations and residual investigation**
- v1 (niter=1000): stopped on iteration limit before reaching threshold 
  (residual RMS 0.002416)
- v2 (niter=10000, threshold=0.008 Jy): stopped correctly on threshold, 
  but residual RMS barely changed (0.002373) and a ring-shaped structured 
  residual persisted — ruling out "insufficient iterations" as the cause
- Hypothesis: hogbom (point-source model) cannot represent TW Hya's 
  extended disk structure
  - Multiscale (scales=[0,5,15]): converged normally, modest improvement 
    (RMS 0.002065)
  - Multiscale (scales=[0,5,10]): diverged ("peak residual increased by 
    more than 3x"), RMS worsened to 0.0706 — multiscale is numerically 
    unstable on this sparse (2.25% filled) UV coverage. One run was lost 
    to accidental file corruption (Ctrl+C mid-overwrite); root-caused and 
    discarded rather than kept as data.
- Mask-radius test (hogbom): residual plateau shrinks consistently as 
  mask radius increases (r=20px → RMS 0.005485; r=45px → RMS 0.004260), 
  supporting the extended-source hypothesis with a reproducible trend.

**Conclusion**: Through elimination (iteration count → threshold → 
deconvolver choice → mask size), the structured residual is attributed 
to TW Hya being a genuinely extended protoplanetary disk rather than a 
point source — consistent with its known astrophysical classification, 
independently rediscovered here through debugging rather than assumed 
from prior knowledge.

**Next**: widen mask radius further to find the convergence point; retry 
multiscale with finer, more closely-spaced scales (e.g. [0,3,7])

Day 4 (08/08): Quantitative Validation Overturns Prior Hypothesis

**Step 1 — Converting mask radius to angular size, literature comparison**
- r=20px, r=45px → 2.35″, 5.30″ (at 0.1177″/px)
- TW Hya's standard continuum disk radius is ~60 au (≈1.0–1.15″), up to 
  ~100 au (≈1.7–1.9″) in the deepest observations
- **Discrepancy found**: yesterday's masks were far larger than the 
  actual disk — the conclusion that "the disk is extended, so residual 
  improves as the mask grows" was likely an overinterpretation
- Literature confirms sparse/poorly-sampled UV coverage like this dataset 
  produces complex sidelobe patterns in the synthesized beam, making 
  CLEAN results highly sensitive to imaging parameters (weighting, 
  multiscale scales) — consistent with what's being observed here

**Step 2 — Re-testing with a literature-scaled mask (r=12px = 1.4″)**
- RMS 0.005642 — worse than both r=20px (0.005485) and r=45px (0.004260)
- Comparing all three mask results: the outer bright artifacts sit at 
  the same positions regardless of mask size
- **Hypothesis revised**: mask size is not the controlling variable. The 
  RMS plateau (0.002–0.006 range) is more likely a structural imaging 
  limitation from the sparse UV coverage of this compact 26-antenna 
  array, not a reflection of the disk's physical extent

**Step 3 — Multiscale retry with finer scales ([0,3,7])**
- Converged cleanly (no divergence, unlike [0,5,15]/[0,5,10])
- RMS 0.001922 — best of all combinations tried
- Remaining residual ring shrunk to ~8–10px (≈1″ or less) — now the 
  right order of magnitude relative to the literature disk size, 
  consistent with Step 1–2's revised understanding

**Step 4 — Final image**
- Parameters: `deconvolver='multiscale', scales=[0,3,7], 
  threshold='0.008Jy', weighting='natural'`
- `final_image.png`: uniform background noise, smooth central CLEAN 
  source, no visible sidelobes — adopted as this week's representative 
  result

**Project housekeeping**: reorganized into `images/`, `data_arrays/`, 
`logs/` (with CASA's logfile now auto-saving to `logs/casa.log`); 
updated all script paths accordingly.

**Note on process**: today's mask-radius test directly contradicted 
yesterday's conclusion. Rather than defending the earlier hypothesis, 
the mask-size explanation was dropped and re-attributed to UV coverage 
sparsity — a revision supported independently by the multiscale-scale 
results in Step 3.

Day 5 (08/10): Quantitative Source Size Measurement & Literature Reconciliation

**Step 1 — `imfit()` on the final image**
- Target: `tclean_multiscale_fine.image` (finalized 8/8)
- Convolved (as-observed) fit: major 1.206″, minor 1.182″, PA 124.16°
- `ispoint: false` — CASA statistically confirms the source is resolved, 
  not a point source
- Restoring beam: major 0.609″, minor 0.470″

**Step 2 — Manual deconvolution**
- `imfit` did not return a deconvolved size, so computed it directly via 
  Gaussian quadrature subtraction (observed² − beam² = true source²)
- Deconvolved: major 1.041″ (62.5 au), minor 1.085″ (65.1 au) → disk 
  radius ≈ 31–33 au

**Step 3 — Literature comparison**
- Standard high-resolution continuum measurements place TW Hya's disk 
  radius at ~60 au (deepest observations up to ~100 au)
- Our measurement (31–33 au) is about half the standard value, but 
  matches its order of magnitude
- Attributed the gap to sensitivity: this Cycle 0, 26-antenna compact 
  array likely detects only the bright disk core, with the faint outer 
  disk lost below the noise floor — consistent with the sensitivity 
  limitations noted in the same literature (confirmed 8/8)
- Noted the measured size (1.04–1.08″) is comparable in magnitude to the 
  restoring beam (0.61″) — the source is only marginally resolved, not 
  comfortably resolved, which bounds how much confidence to place in the 
  exact size

**Housekeeping**: fixed a print-path mismatch in `dirty_beam.py`/
`dirty_image.py` completion messages.

---

## Week Summary (8/6–8/9): One Complete Analysis Cycle

8/6    UV coverage → confirmed sparse sampling


Day 6 (08/11): Project Housekeeping — Final Cleanup

Separated final deliverables from debugging history:
- `outputs/final/`: adopted result (`tclean_multiscale_fine.*`)
- `outputs/debug_runs/`: preserved intermediate tclean runs from this 
  week's parameter debugging (niter=0 validation, iteration-limit/
  threshold retries, mask radius experiments at r=12/20/45px)

Updated path references in `check_residual_multiscale_fine.py`, 
`final_image.py`, `measure_source_size.py`; re-ran both to confirm 
identical output to 8/9 (major 1.206″, ispoint: false, etc.) — cleanup 
did not alter results.

---

## Project Structure (final)
