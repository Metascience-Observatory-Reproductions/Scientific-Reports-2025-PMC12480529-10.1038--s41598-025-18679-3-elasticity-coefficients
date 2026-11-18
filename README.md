# Reproducing data in "Operating strategy for load service entities using flexible real-time pricing through stochastic dual dynamic programming" with a random number generator

**Summary**

- 90 of the 96 hourly cells in the first four rows of Table 2 (the coefficients α<sub>t,t</sub>, α<sub>t,t-1</sub>, α<sub>t,t-2</sub> and α<sub>t,0</sub>, hours 1-24) are reproduced to the printed two decimals by 92 consecutive draws of MATLAB's default random stream, `randn` after `rng('default')`. The screen reported 45 of these cells; the rest were found by following the stream.
- Each row of 23 hours is one run of 23 draws (stream positions 0-22, 23-45, 46-68, 69-91), scaled as `a + b*z` with a different `a` and `b` per row. The fifth row (α<sub>t</sub>) and the hour-24 column do not come from this stream.
- The paper calls Table 2 "Elasticity and coefficients for each time" and says the coefficients are calculated "through regression" on observed demand. It does not say the values were simulated or drawn.
- Not reproduced: 30 of the 120 cells (listed under "Not explained"). The `a` and `b` are fitted to the published values; they are not stated in the paper.

## Paper

Choi W., Im J., Lee J., Chung J.-H., Lee D. "Operating strategy for load service entities using flexible real-time pricing through stochastic dual dynamic programming." *Scientific Reports* 15, article 33576 (2025). [doi:10.1038/s41598-025-18679-3](https://doi.org/10.1038/s41598-025-18679-3) · [Europe PMC](https://europepmc.org/article/PMC/PMC12480529).

## Table

Table 2 has five rows and 24 hourly columns, printed in two halves (hours 1-12 and 13-24). The caption is "Elasticity and coefficients for each time." The text says: "Table 2 presents the elasticity and coefficients for each time point." (Simulation setting.) Elsewhere: "each coefficient is calculated through regression" and the coefficient "is estimated by using the DA demand" (Elasticity of electricity demand design); "Next, calculate the coefficients, which represent contributions for self and cross elasticity using regression." (Fig. 4 caption). On software: "The proposed SDDP algorithm is implemented using MATLAB." (Computational requirements.)

The data availability statement reads: "The datasets analysed during the current study are publicly available from the following sources:" the Korea Power Exchange e-PSIS portal and the Korean Open Data Portal; "Other datasets analysed during the current study available from the corresponding author on reasonable request." No sentence says Table 2 was generated or simulated.

## Finding

Run in a fresh MATLAB session, this reproduces the 90 cells (rounded to two decimals):

```matlab
rng('default')                           % Mersenne Twister, seed 5489 (same as rng(0))
z = randn(23, 4);                        % 92 draws; column k = hours 1-23 of row k
a_tt  = [12.979 + 2.235*z(1:12,1);  12.975 + 2.236*z(13:23,1)];   % alpha_t,t
a_tt1 = [ 1.734 + 0.892*z(1:12,2);   1.733 + 0.894*z(13:23,2)];   % alpha_t,t-1
a_tt2 =  -13.505 + 2.236*z(:,3);                                    % alpha_t,t-2
a_t0  =    8.178 + 1.732*z(:,4);   % hours 2-13, 15-23 only; hours 17 and 18 take each other's draw
```

- Each row is an affine image of normal draws: centres about 13.0, 1.7, -13.5 and 8.2, spreads about 2.24, 0.89, 2.24 and 1.73.
- Stream positions are consecutive across rows: 0-22, 23-45, 46-68, 69-91 (hours 1-23 of each row). One program drew the four rows in order.
- Rows α<sub>t,t</sub> and α<sub>t,t-1</sub> need a slightly different `a` and `b` for hours 1-12 and 13-23: no single pair reproduces all 23 cells to the printed step (worst error 0.0060 and 0.0051, against 0.005). α<sub>t,t-2</sub> (23 cells) and α<sub>t,0</sub> (21 cells) each need one pair. No derived columns were found.
- In α<sub>t,0</sub>, hours 17 and 18 (9.62 and 9.38) equal the draws of slots 18 and 17, in swapped order (differences -0.004 and -0.005); at their own slots the draws give 9.385 and 9.624. These 2 cells are counted among the 90 but are an ordering exception.
- The paper does not say the values were simulated (see "Table" above).

```
pip install -r requirements.txt
python replay.py        # ends: 90 of 90 claimed cells reproduced.
octave --no-gui --quiet replay.m   # ends: 90 of 90 claimed cells reproduced.
```

## Published vs generated values

The first four rows of Table 2. "Generated" is the script's output rounded to two decimals; `compare.csv` has the unrounded values and differences. † hours 17 and 18 of α<sub>t,0</sub> equal the draw of the other slot. ‡ not reproduced: the draw at its own slot is shown. — no stream position (hour 24).

<table>
  <thead>
    <tr><th rowspan="2">Time (hour)</th><th colspan="2">α<sub>t,t</sub></th><th colspan="2">α<sub>t,t-1</sub></th><th colspan="2">α<sub>t,t-2</sub></th><th colspan="2">α<sub>t,0</sub></th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td align="center">1</td><td align="right">14.18</td><td align="right">14.18</td><td align="right">3.19</td><td align="right">3.19</td><td align="right">-13.87</td><td align="right">-13.87</td><td align="right">12.23</td><td align="right">12.25‡</td></tr>
    <tr><td align="center">2</td><td align="right">17.08</td><td align="right">17.08</td><td align="right">2.17</td><td align="right">2.17</td><td align="right">-12.10</td><td align="right">-12.10</td><td align="right">7.11</td><td align="right">7.11</td></tr>
    <tr><td align="center">3</td><td align="right">7.93</td><td align="right">7.93</td><td align="right">2.66</td><td align="right">2.66</td><td align="right">-11.06</td><td align="right">-11.06</td><td align="right">9.47</td><td align="right">9.47</td></tr>
    <tr><td align="center">4</td><td align="right">14.91</td><td align="right">14.91</td><td align="right">2.38</td><td align="right">2.38</td><td align="right">-11.02</td><td align="right">-11.02</td><td align="right">7.84</td><td align="right">7.84</td></tr>
    <tr><td align="center">5</td><td align="right">13.69</td><td align="right">13.69</td><td align="right">1.46</td><td align="right">1.46</td><td align="right">-15.44</td><td align="right">-15.44</td><td align="right">9.72</td><td align="right">9.72</td></tr>
    <tr><td align="center">6</td><td align="right">10.06</td><td align="right">10.06</td><td align="right">2.00</td><td align="right">2.00</td><td align="right">-13.33</td><td align="right">-13.33</td><td align="right">6.85</td><td align="right">6.85</td></tr>
    <tr><td align="center">7</td><td align="right">12.01</td><td align="right">12.01</td><td align="right">1.03</td><td align="right">1.03</td><td align="right">-16.22</td><td align="right">-16.22</td><td align="right">5.75</td><td align="right">5.75</td></tr>
    <tr><td align="center">8</td><td align="right">13.74</td><td align="right">13.74</td><td align="right">2.53</td><td align="right">2.53</td><td align="right">-15.99</td><td align="right">-15.99</td><td align="right">5.71</td><td align="right">5.71</td></tr>
    <tr><td align="center">9</td><td align="right">20.98</td><td align="right">20.98</td><td align="right">0.71</td><td align="right">0.71</td><td align="right">-13.52</td><td align="right">-13.52</td><td align="right">9.02</td><td align="right">9.02</td></tr>
    <tr><td align="center">10</td><td align="right">19.17</td><td align="right">19.17</td><td align="right">0.78</td><td align="right">0.78</td><td align="right">-10.08</td><td align="right">-10.08</td><td align="right">7.87</td><td align="right">7.87</td></tr>
    <tr><td align="center">11</td><td align="right">9.96</td><td align="right">9.96</td><td align="right">1.01</td><td align="right">1.01</td><td align="right">-15.23</td><td align="right">-15.23</td><td align="right">7.84</td><td align="right">7.84</td></tr>
    <tr><td align="center">12</td><td align="right">19.76</td><td align="right">19.76</td><td align="right">-0.89</td><td align="right">-0.89</td><td align="right">-12.67</td><td align="right">-12.67</td><td align="right">10.64</td><td align="right">10.64</td></tr>
    <tr><td align="center">13</td><td align="right">14.60</td><td align="right">14.60</td><td align="right">3.02</td><td align="right">3.02</td><td align="right">-14.01</td><td align="right">-14.01</td><td align="right">8.68</td><td align="right">8.68</td></tr>
    <tr><td align="center">14</td><td align="right">12.83</td><td align="right">12.83</td><td align="right">2.02</td><td align="right">2.02</td><td align="right">-11.01</td><td align="right">-11.01</td><td align="right">8.53</td><td align="right">8.52‡</td></tr>
    <tr><td align="center">15</td><td align="right">14.57</td><td align="right">14.57</td><td align="right">1.06</td><td align="right">1.06</td><td align="right">-15.94</td><td align="right">-15.94</td><td align="right">10.93</td><td align="right">10.93</td></tr>
    <tr><td align="center">16</td><td align="right">12.52</td><td align="right">12.52</td><td align="right">2.96</td><td align="right">2.96</td><td align="right">-13.43</td><td align="right">-13.43</td><td align="right">6.78</td><td align="right">6.78</td></tr>
    <tr><td align="center">17</td><td align="right">12.70</td><td align="right">12.70</td><td align="right">0.20</td><td align="right">0.20</td><td align="right">-12.27</td><td align="right">-12.27</td><td align="right">9.62</td><td align="right">9.62†</td></tr>
    <tr><td align="center">18</td><td align="right">16.31</td><td align="right">16.31</td><td align="right">1.64</td><td align="right">1.64</td><td align="right">-11.04</td><td align="right">-11.04</td><td align="right">9.38</td><td align="right">9.38†</td></tr>
    <tr><td align="center">19</td><td align="right">16.13</td><td align="right">16.13</td><td align="right">1.52</td><td align="right">1.52</td><td align="right">-10.05</td><td align="right">-10.05</td><td align="right">7.76</td><td align="right">7.76</td></tr>
    <tr><td align="center">20</td><td align="right">16.14</td><td align="right">16.14</td><td align="right">2.02</td><td align="right">2.02</td><td align="right">-13.31</td><td align="right">-13.31</td><td align="right">8.55</td><td align="right">8.55</td></tr>
    <tr><td align="center">21</td><td align="right">14.48</td><td align="right">14.48</td><td align="right">2.01</td><td align="right">2.01</td><td align="right">-16.84</td><td align="right">-16.84</td><td align="right">6.16</td><td align="right">6.16</td></tr>
    <tr><td align="center">22</td><td align="right">10.28</td><td align="right">10.28</td><td align="right">0.96</td><td align="right">0.96</td><td align="right">-15.16</td><td align="right">-15.16</td><td align="right">6.19</td><td align="right">6.19</td></tr>
    <tr><td align="center">23</td><td align="right">14.58</td><td align="right">14.58</td><td align="right">1.71</td><td align="right">1.71</td><td align="right">-15.88</td><td align="right">-15.88</td><td align="right">8.36</td><td align="right">8.36</td></tr>
    <tr><td align="center">24</td><td align="right">12.98</td><td align="right">—</td><td align="right">1.73</td><td align="right">—</td><td align="right">-13.51</td><td align="right">—</td><td align="right">8.18</td><td align="right">—</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **One pair per row?** The smallest worst-case error of a single `a + b*z` over a whole row: α<sub>t,t</sub> 0.0060, α<sub>t,t-1</sub> 0.0051, α<sub>t,t-2</sub> 0.0044, α<sub>t,0</sub> (21 cells) 0.0044. The printed half-step is 0.005, so the first two rows are split in two blocks.
2. **Hours 1, 14, 17, 18 of α<sub>t,0</sub>.** At their own slots the draws give 12.249 (published 12.23), 8.521 (8.53), 9.385 (9.62) and 9.624 (9.38). Hours 17 and 18 match when swapped; hours 1 and 14 do not match anywhere (see "Not explained").
3. **Hour 24.** The four published values are 12.98, 1.73, -13.51 and 8.18. As draws, (value - a)/b is +0.0022, -0.0034, -0.0022 and +0.0012: each equals its row's `a`, the value of a draw of zero, to within the printed precision. No stream position in 0-1999 gives two or more of the four values, and no 24th-row layout does better than 1 of 4.
4. **α<sub>t</sub> row.** The largest |correlation| of the 24 values with any 24 consecutive draws of positions 0-1999 is 0.68 (the four reproduced rows: 1.00, 1.00, 1.00, 0.9991). Its lag-1 autocorrelation is 0.73 (the reproduced rows: -0.09, -0.14, 0.16, -0.03), and its correlations with the other four rows are 0.06, -0.20, -0.01 and -0.24. A saved `rngdetect screen` of all five rows (`screen/`) returned four hits, one per reproduced row (`matlab:normal`, seed 0, positions 0, 23, 46, 69), none for α<sub>t</sub>.
5. **Signs.** α<sub>t,t-2</sub> is negative in all 24 hours; under the fitted normal the chance of a positive draw is 8e-10.
6. **Scales.** The fitted scales are close to √5 (α<sub>t,t-2</sub>: with b = 2.23607 the worst error is 0.0044) and √3 (α<sub>t,0</sub>: b = 1.73205, worst error 0.0044). No reason is known.
7. **PDF text.** The 5 rows of Table 2 in the PDF's text layer equal `table2.csv`.
8. **Paper's own statistics.** None in Table 2 can be recomputed; the text's demand-price correlation of 0.44 needs the market data.

## Not explained

- **Hour 24 of the four rows** (12.98, 1.73, -13.51, 8.18): not the output of a draw at any stream position tested (observation 3); they sit at the rows' `a`. The paper does not say what they are.
- **α<sub>t,0</sub> hour 1** (12.23) and **hour 14** (8.53): 0.019 and 0.009 from the draws at their slots, beyond half the printed step (0.005). They may have been edited after drawing, or the draws used other parameters.
- **The α<sub>t</sub> row** (24 cells, 0.81-3.30): not reproduced by any generator in the screen. Its lag-1 autocorrelation is 0.73, unlike the draws (observation 4).
- **Different `a`, `b` per half** for α<sub>t,t</sub> and α<sub>t,t-1</sub>, and `a`, `b` that are not round numbers. A transformation after drawing might explain this; none was found.
- Why there are 23 draws per row and not 24 is not known.

## Open checks

- The authors' code and the market data (Korea Power Exchange, Korean Open Data Portal) were not examined; no earlier version of Table 2 was found in a title search of arXiv and Crossref.
- Whether the paper's figures were produced from these values was not tested; they are not published as numbers.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- Stream positions count draws of MATLAB's `randn` (0-based), not 32-bit words: each draw uses two Mersenne Twister words, and occasionally more (wedge and tail tests of the ziggurat method). `replay.py` therefore rebuilds `randn` from the raw words; it matches MATLAB's output to about 1e-14. The remark on "NumPy's legacy polar method" in the generated section below does not apply to this paper.
- The kit below covers the 45 cells the screen matched; its `a`, `b` differ slightly from `replay.py`'s (e.g. 0.895 against 0.894) because each fit used fewer cells.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 2, row '\documentclass[12pt]{minimal} \usepackage{amsmath} \usepacka' | `matlab:normal`, seed 0, value = `12.975 + 2.236 * draw` | — | 12–22 | 11 of 11 |
| F1B2 | Table 2, row '\documentclass[12pt]{minimal} \usepackage{amsmath} \usepacka' | `matlab:normal`, seed 0, value = `1.733 + 0.895 * draw` | — | 35–45 | 11 of 11 |
| F2B1 | Table 2, row '\documentclass[12pt]{minimal} \usepackage{amsmath} \usepacka' | `matlab:normal`, seed 0, value = `12.979 + 2.235 * draw` | — | 0–11 | 12 of 12 |
| F2B2 | Table 2, row '\documentclass[12pt]{minimal} \usepackage{amsmath} \usepacka' | `matlab:normal`, seed 0, value = `8.177 + 1.733 * draw` | — | 69–80 | 11 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table2.csv` | Table 2 as printed (5 rows x 24 hours), ASCII minus signs |
| `replay.py` | regenerates the 90 cells with NumPy only (MATLAB `randn` re-implemented); writes `compare.csv` and `not_reproduced.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB; in Octave the state file and ziggurat code replace `randn` |
| `checks.py` | the supporting observations above |
| `compare.csv` | published, generated and diff for the 90 reproduced cells |
| `not_reproduced.csv` | the 30 other cells of Table 2 |
| `readme_tables.py` | builds the table in this README from the CSVs |
| `screen/` | the `rngdetect screen` input (`table2_columns.csv`) and output (`table2_columns.screen.json`) |
| `requirements.txt` | `numpy`, `scipy` (`checks.py` only) |
| `rngdetect_replay_kit/` | the screen's own replay of its 45 matched cells |
| `sources/` | the article PDF, not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This paper was supported by Konkuk University in 2022 (Grant No. 2022)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
