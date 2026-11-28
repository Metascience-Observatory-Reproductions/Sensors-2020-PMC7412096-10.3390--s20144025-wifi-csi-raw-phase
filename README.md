# Reproducing data in "Wi-SL: Contactless Fine-Grained Gesture Recognition Uses Channel State Information" with a random number generator

**Summary**

- Every plotted point of Figure 6b (page 8) is equal to the output of MATLAB's default random stream (`rng('default')`, `rand`, seed 5489): 396 of the 397 "Raw Phase" dots (4 series of 99 dots) and all 99 vertices of the "Processed Phase" line, 495 points in all, within the resolution of the PDF.
- Recipe: raw phase `-3.6 + 7.2 * rand` (draws 5646-6041, one series after another) and processed phase `-0.1 + 0.25 * rand` (the next 99 draws, 6042-6140).
- The text presents the raw phases as "contained in the collected CSI", and the processed phase as the result of a linear transformation ("The original phase is processed by linear transformation"). It does not say they were generated.
- The raw values lie in -3.6 to 3.6 rad, a width of 7.2 rad, while the text says the raw phases are "randomly distributed on [0,2π]" (6.28 rad). The 99 processed values come from separate draws that follow the 396 raw draws.

## Paper

Zhanjun Hao, Yu Duan, Xiaochao Dang, Yang Liu, Daiyang Zhang. "Wi-SL: Contactless Fine-Grained Gesture Recognition Uses Channel State Information". *Sensors* 2020, 20(14), 4025. [doi:10.3390/s20144025](https://doi.org/10.3390/s20144025) · [Europe PMC PMC7412096](https://europepmc.org/article/PMC/PMC7412096)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values are the plotted points of Figure 6b, which sits next to a polar plot (6a) of "Raw Phase". Panel b shows phase (rad) against "Package Index" 0-1000: 4 runs of 99 cyan dots at package index 10, 20, ..., 990, and a red line "Processed Phase" through 99 vertices near 0. The figure is a vector graphic in the article PDF, so `extract_figure_points.py` reads the dot positions and the axis ticks from it and writes `<repo>.csv` (496 points: 397 dots and 99 line vertices; the legend marker is left out).

What the paper says:

- Caption, Figure 6: "Raw phase and phase processed by linear transformation. (a) Randomly distributed raw phase data; (b) phase data after linear transformation."
- Section 3.2.2 (Obtain A Stable Phase Difference): "The phase data contained in the collected CSI, as shown in Figure 6a, are randomly distributed on [0,2π]." and "The original phase is processed by linear transformation, and the processed result is shown in Figure 6b."
- The article has no data availability statement and no sentence saying that Figure 6 shows simulated or illustrative values. Section 4.1 (Experimental Configuration) describes the collection: "Set the packet sending rate to 50 packet/s, sample 5000 packets at a time".

## Finding

Generating code (MATLAB; runs in GNU Octave):

```matlab
rng('default');                                % Mersenne Twister, seed 5489
rand(5646, 1);                                 % draws 0-5645: not used by Figure 6b
package_index = (10:10:990)';                  % x positions of every series
raw_phase = -3.6 + 7.2 * rand(99, 4);          % "Raw Phase": 4 series, draws 5646-6041
processed_phase = -0.1 + 0.25 * rand(99, 1);   % "Processed Phase": draws 6042-6140
```

- **Ranges.** Raw phase: uniform on [-3.6, 3.6) rad. Processed phase: uniform on [-0.1, 0.15) rad. A free least-squares fit of the plotted points to the draws gives these constants to three decimals (`checks.py`, check 2).
- **Stream positions.** One program, seeded once, draws 99 x 4 raw values (column by column, so series 1 is draws 5646-5744, series 4 is 5943-6041) and then 99 processed values (6042-6140). The run is contiguous. The 5646 earlier draws are not used by any point of this panel.
- **Derived columns.** None: the processed phase comes from its own draws, after the raw ones.
- **Precision.** The PDF stores coordinates in steps of 0.06 pt (0.004 rad on this axis), so there are no printed digits to match. A point counts as reproduced when it lies within 0.004 rad of the generated value; the largest difference is 0.0036 rad. The points sit a constant 0.0015 rad (0.02 pt) from the generated values, the same for both groups (`checks.py`, check 1).
- **Not stated by the paper.** The paper does not say the plotted values were generated or simulated.

Run: `python replay.py` writes `compare.csv` and ends with

`495 of 495 claimed points reproduced within 0.004 rad by RandomState(5489) draws 5646-6140`

and `octave --no-gui --quiet replay.m` ends with `495 of 495 claimed points reproduced in MATLAB/Octave`.

## Published vs generated values

Published values are read from the PDF with the axis ticks (rad). The rest of each group is in `compare.csv`.

<table>
<tr><th rowspan="2">Group (draws)</th><th rowspan="2">point</th><th rowspan="2">Package Index</th><th colspan="3">Phase (rad)</th></tr>
<tr><th>published (PDF)</th><th>generated</th><th>diff</th></tr>
<tr><td rowspan="7">Raw Phase, series 1<br>draws 5646-5744</td><td>1 (not claimed)</td><td>10</td><td>2.299</td><td>2.055</td><td>+0.2440</td></tr>
<tr><td>2</td><td>10</td><td>2.053</td><td>2.055</td><td>-0.0014</td></tr>
<tr><td>3</td><td>20</td><td>0.736</td><td>0.737</td><td>-0.0017</td></tr>
<tr><td>4</td><td>30</td><td>-0.247</td><td>-0.245</td><td>-0.0019</td></tr>
<tr><td colspan="5" align="center">rest of the group in compare.csv</td></tr>
<tr><td>99</td><td>980</td><td>-0.614</td><td>-0.613</td><td>-0.0009</td></tr>
<tr><td>100</td><td>990</td><td>-0.015</td><td>-0.012</td><td>-0.0025</td></tr>
<tr><td rowspan="7">Raw Phase, series 2<br>draws 5745-5843</td><td>101</td><td>10</td><td>3.232</td><td>3.234</td><td>-0.0013</td></tr>
<tr><td>102</td><td>20</td><td>3.260</td><td>3.263</td><td>-0.0028</td></tr>
<tr><td>103</td><td>30</td><td>1.676</td><td>1.677</td><td>-0.0011</td></tr>
<tr><td>104</td><td>40</td><td>-0.832</td><td>-0.830</td><td>-0.0013</td></tr>
<tr><td colspan="5" align="center">rest of the group in compare.csv</td></tr>
<tr><td>198</td><td>980</td><td>2.838</td><td>2.840</td><td>-0.0021</td></tr>
<tr><td>199</td><td>990</td><td>-0.825</td><td>-0.823</td><td>-0.0024</td></tr>
<tr><td rowspan="7">Raw Phase, series 3<br>draws 5844-5942</td><td>200</td><td>10</td><td>-1.499</td><td>-1.497</td><td>-0.0017</td></tr>
<tr><td>201</td><td>20</td><td>-1.917</td><td>-1.915</td><td>-0.0019</td></tr>
<tr><td>202</td><td>30</td><td>-2.156</td><td>-2.153</td><td>-0.0025</td></tr>
<tr><td>203</td><td>40</td><td>-0.864</td><td>-0.862</td><td>-0.0017</td></tr>
<tr><td colspan="5" align="center">rest of the group in compare.csv</td></tr>
<tr><td>297</td><td>980</td><td>0.294</td><td>0.295</td><td>-0.0008</td></tr>
<tr><td>298</td><td>990</td><td>-3.104</td><td>-3.104</td><td>-0.0007</td></tr>
<tr><td rowspan="7">Raw Phase, series 4<br>draws 5943-6041</td><td>299</td><td>10</td><td>3.516</td><td>3.517</td><td>-0.0007</td></tr>
<tr><td>300</td><td>20</td><td>-1.793</td><td>-1.792</td><td>-0.0011</td></tr>
<tr><td>301</td><td>30</td><td>-1.330</td><td>-1.329</td><td>-0.0019</td></tr>
<tr><td>302</td><td>40</td><td>-1.437</td><td>-1.435</td><td>-0.0018</td></tr>
<tr><td colspan="5" align="center">rest of the group in compare.csv</td></tr>
<tr><td>396</td><td>980</td><td>1.505</td><td>1.507</td><td>-0.0012</td></tr>
<tr><td>397</td><td>990</td><td>1.017</td><td>1.018</td><td>-0.0006</td></tr>
<tr><td rowspan="7">Processed Phase<br>draws 6042-6140</td><td>398</td><td>10</td><td>-0.058</td><td>-0.056</td><td>-0.0011</td></tr>
<tr><td>399</td><td>20</td><td>-0.087</td><td>-0.084</td><td>-0.0030</td></tr>
<tr><td>400</td><td>30</td><td>0.002</td><td>0.002</td><td>+0.0005</td></tr>
<tr><td>401</td><td>40</td><td>0.015</td><td>0.016</td><td>-0.0008</td></tr>
<tr><td colspan="5" align="center">rest of the group in compare.csv</td></tr>
<tr><td>495</td><td>980</td><td>-0.066</td><td>-0.064</td><td>-0.0023</td></tr>
<tr><td>496</td><td>990</td><td>-0.041</td><td>-0.039</td><td>-0.0017</td></tr>
</table>
## Figure overlays

Red ring: published point that the generator reproduces; black `+`: the generated value; grey ring: extracted point that is not reproduced.

![Figure 6: 495 of 496 points reproduced](overlays/figure_6_overlay.png)

Figure 6 of Hao et al. 2020 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. Raw phase: 396 of 396 claimed dots, and processed phase: 99 of 99 vertices, lie within 0.004 rad of the generated value. The chance of one raw point falling inside that window by accident is 1.1e-3 (processed: 3.2e-2), and the 495 points are matched in order at consecutive draws.
2. A free fit of the plotted points to the draws recovers the constants without assuming them: raw `a = -3.6014, b = 7.1998`; processed `a = -0.1017, b = 0.2503`.
3. Layout: five contiguous runs of 99 points (package index 10-990), draws 5646-5744, 5745-5843, 5844-5942, 5943-6041 and 6042-6140.
4. The plotted raw phases span -3.59 to +3.58 rad (width 7.17 rad); 51% are negative. The text says "randomly distributed on [0,2π]" (6.28 rad wide, all non-negative).
5. Control: 40 other seeds (0-39) reach at most 4 of 99 matches for series 2 at any offset in their first 12,000 draws; seed 5489 gives 99 of 99 at offset 5745.
6. Panel (a), the polar plot of "Raw Phase" (281 dots): no stretch of 60 consecutive dots (angle or radius) correlates with any 60 consecutive draws of the first 30,000 (largest |r| 0.62; a reproduced stretch gives about 1).

## Not explained

- **One extra dot.** The first dot of series 1 (point 1, package index 10, 2.30 rad) sits at the same package index as the next dot, which is the one the draw at that position reproduces. Point 1 matches no draw at its position; it is listed in `compare.csv` and not counted as reproduced. It might be a point drawn separately (for example a first or reference sample); not tested.
- **Draws 0-5645.** The stream is advanced by 5646 draws before the first plotted value. What used them is unknown; panel (a) is not reproduced by a direct match (check 6), so it may have used another recipe or a transformation not tried here.
- **The 0.0015 rad offset** between the PDF points and the generated values is the same for both groups (about 0.02 pt). It is probably how the PDF rounds marker rectangles; not verified.
- Whether the published figure was drawn by MATLAB `rand` is inferred from the stream match and the figure's appearance; the paper names no software for it.

## Open checks

- An earlier version (a dissertation or conference paper by the same authors) was not searched for.
- The raw-data CSI of this study is not available, so the figure cannot be compared with real captured phases.
- Other figures of the article with vector plots (for example Figures 5, 8, 9, 10, 11, 15-20) were not re-screened here; the screen reported only page 8.
- Whether the processed phase can be obtained from the raw phase by the paper's linear transformation is not tested.

## Technical notes

- `numpy_legacy:uniform` = `np.random.RandomState(5489).random_sample()`, which is also MATLAB's default `rand` (Mersenne Twister, 53-bit doubles from two 32-bit words each). Draw 5646 therefore starts at 32-bit word 11292.
- Octave reproduces MATLAB's stream after loading `mt19937_seed5489_state.txt` (624 words and a final `1`).
- The PDF draws the four raw series left to right, one after the other; `extract_figure_points.py` splits them where x steps back. The legend marker is drawn last and is dropped.
- Axis calibration uses the tick marks (y: -4 to 4 rad, x: 0 to 1000); the tick labels are graphics, so their values are entered in the script from the printed figure.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-28).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.42874399607157 + -101.30141988296609 * np.random.random_sample(5800)` | `rng('default')`, then `224.42874399607157 + -101.30141988296609 * rand(5800, 1)` | 5788–5799 | 0 of 11 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.43473071470936 + -101.30123687361596 * np.random.random_sample(5825)` | `rng('default')`, then `224.43473071470936 + -101.30123687361596 * rand(5825, 1)` | 5813–5824 | 0 of 12 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.43352058764702 + -101.30614297636903 * np.random.random_sample(5898)` | `rng('default')`, then `224.43352058764702 + -101.30614297636903 * rand(5898, 1)` | 5887–5897 | 0 of 9 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.4364730333896 + -101.30711547760956 * np.random.random_sample(5663)` | `rng('default')`, then `224.4364730333896 + -101.30711547760956 * rand(5663, 1)` | 5653–5662 | 0 of 9 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.4383856905621 + -101.31316227283257 * np.random.random_sample(5966)` | `rng('default')`, then `224.4383856905621 + -101.31316227283257 * rand(5966, 1)` | 5956–5965 | 0 of 9 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.44535845842933 + -101.33014299849337 * np.random.random_sample(6042)` | `rng('default')`, then `224.44535845842933 + -101.33014299849337 * rand(6042, 1)` | 6032–6041 | 0 of 8 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.43777788557847 + -101.29889329616692 * np.random.random_sample(5680)` | `rng('default')`, then `224.43777788557847 + -101.29889329616692 * rand(5680, 1)` | 5671–5679 | 0 of 7 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC7412096.1/PMC7412096.1.pdf [page 8], y 'p8-fam4' | `np.random.seed(5489)`, then `224.44378537360922 + -101.31300258485768 * np.random.random_sample(5756)` | `rng('default')`, then `224.44378537360922 + -101.31300258485768 * rand(5756, 1)` | 5747–5755 | 0 of 8 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Sensors-2020-PMC7412096-10.3390--s20144025-wifi-csi-raw-phase.csv` | the plotted points of Figure 6b read from the PDF, with phase in rad |
| `extract_figure_points.py` | reads the points and axis ticks from `sources/10.3390--s20144025.pdf` (PyMuPDF), writes the CSV and `axis_calibration.txt` |
| `axis_calibration.txt` | the y and x calibration used by the scripts |
| `replay.py` | regenerates every point with NumPy, writes `compare.csv`, exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for each point |
| `checks.py` | supporting observations |
| `make_overlays.py`, `overlays/figure_6_overlay.png` | the marked-up figure |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

(`extract_figure_points.py` and `make_overlays.py` need the article PDF in `sources/10.3390--s20144025.pdf`; it is not redistributed.)

**Funding stated** (Funding). "This work was supported by the National Natural Science Foundation of China under grant nos. 61762079 and 61662070."
