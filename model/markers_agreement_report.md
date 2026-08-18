# HVCI marker-layer agreement report

- Model: `claude-sonnet-5`
- Units compared: **308**
- Cohen's kappa is reported but should not be read on its own for the binary markers: at these prevalences it is unstable, which is why the codebook specifies percentage agreement. PABAK, sensitivity and specificity are given alongside.

## Binary markers, unit level

Raw counts are given so that any other agreement statistic can be recomputed from this table without returning to the data.

| Marker | n | TP | FN | FP | TN | Human prev. | Model prev. | Agreement | PABAK | Gwet's AC1 | Sens. | Spec. | kappa |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C5 | 308 | 46 | 14 | 18 | 230 | 19.5% | 20.8% | 89.6% | 0.792 | **0.847** | 0.77 | 0.93 | 0.677 |
| C8 | 308 | 29 | 1 | 168 | 110 | 9.7% | 64.0% | 45.1% | -0.097 | **-0.026** | 0.97 | 0.40 | 0.104 |
| G1 | 308 | 24 | 8 | 51 | 225 | 10.4% | 24.4% | 80.8% | 0.617 | **0.731** | 0.75 | 0.82 | 0.355 |
| G2 | 308 | 1 | 4 | 1 | 302 | 1.6% | 0.6% | 98.4% | 0.968 | **0.983** | 0.20 | 1.00 | 0.279 |
| G3 | 308 | 2 | 1 | 15 | 290 | 1.0% | 5.5% | 94.8% | 0.896 | **0.945** | 0.67 | 0.95 | 0.187 |
| G4 | 308 | 4 | 12 | 2 | 290 | 5.2% | 1.9% | 95.5% | 0.909 | **0.951** | 0.25 | 0.99 | 0.345 |
| G5 | 308 | 3 | 1 | 9 | 295 | 1.3% | 3.9% | 96.8% | 0.935 | **0.966** | 0.75 | 0.97 | 0.363 |
| D1 | 308 | 2 | 1 | 7 | 298 | 1.0% | 2.9% | 97.4% | 0.948 | **0.973** | 0.67 | 0.98 | 0.323 |
| D2 | 308 | 8 | 0 | 9 | 291 | 2.6% | 5.5% | 97.1% | 0.942 | **0.968** | 1.00 | 0.97 | 0.627 |
| D3 | 308 | 0 | 0 | 39 | 269 | 0.0% | 12.7% | 87.3% | 0.747 | **0.856** | - | 0.87 | 0.000 |

No single coefficient can be read on its own here. Cohen's kappa is depressed by the skewed prevalence of these markers. PABAK and Gwet's AC1 correct for that, but they introduce the opposite trap: both reward a rater for correctly saying 'no', so a marker present in 1% of units can score above 0.95 while the model finds only a fifth of the cases the coder recorded. G2 is exactly that: AC1 0.983 against a sensitivity of 0.20. **Sensitivity is therefore the figure that matters for the rare markers**, and the three coefficients are reported together so that the pattern, rather than any one number, carries the conclusion.

## Categorical variables, unit level

| Variable | n | Agreement | kappa |
|---|---:|---:|---:|
| C4 | 308 | 93.2% | 0.610 |
| C7 | 308 | 86.0% | 0.620 |

## G-marker density by street

Mean count of G1-G5 per occupied unit — the indicator the headline findings rest on.

| Street | Quadrant | n | Human | Model | Difference |
|---|---|---:|---:|---:|---:|
| 01_bounces_road_edmonton | Q3 retail only | 40 | 0.067 | 0.200 | +0.133 |
| 02_hatch_lane_chingford | Q1 both up | 31 | 0.040 | 0.320 | +0.280 |
| 03_oldhill_street_clapton | Q1 both up | 29 | 0.000 | 0.545 | +0.545 |
| 04_francis_road_leyton | Q3 retail only | 46 | 0.605 | 0.550 | -0.055 |
| 05_ladbroke_grove | Q2 residential only | 38 | 0.429 | 0.714 | +0.286 |
| 06_commercial_road_limehouse | Q2 residential only | 51 | 0.279 | 0.455 | +0.175 |
| 07_camberwell_road | Q4 both flat | 39 | 0.207 | 0.242 | +0.036 |
| 08_beulah_road_thornton_heath | Q4 both flat | 34 | 0.000 | 0.000 | +0.000 |

Spearman rank correlation across the eight streets: **0.611**. This is the test that matters for the substantive findings: if the model preserves the ordering of streets, the street-level conclusions survive even where unit-level agreement is imperfect.

## G-marker density by quadrant

The quadrant value is the unweighted mean of its two street values, so that the street with more units does not dominate. The pooled figure, which treats the quadrant as one set of units, is given alongside as a sensitivity check.

| Quadrant | streets | n units | Human (street mean) | Model (street mean) | Difference | Human (pooled) | Model (pooled) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 both up | 2 | 60 | 0.020 | 0.433 | +0.413 | 0.021 | 0.426 |
| Q2 residential only | 2 | 89 | 0.354 | 0.584 | +0.231 | 0.346 | 0.570 |
| Q3 retail only | 2 | 86 | 0.336 | 0.375 | +0.039 | 0.368 | 0.400 |
| Q4 both flat | 2 | 73 | 0.103 | 0.121 | +0.018 | 0.113 | 0.138 |

## D-marker density by quadrant

| Quadrant | n units | Human (street mean) | Model (street mean) | Human (pooled) | Model (pooled) |
|---|---:|---:|---:|---:|---:|
| Q1 both up | 60 | 0.048 | 0.184 | 0.050 | 0.183 |
| Q2 residential only | 89 | 0.020 | 0.190 | 0.022 | 0.191 |
| Q3 retail only | 86 | 0.025 | 0.168 | 0.023 | 0.163 |
| Q4 both flat | 73 | 0.051 | 0.310 | 0.055 | 0.315 |

## Do the headline findings survive substitution?

- **(a) decoupling.** Lowest G density: human says *Q1 both up* (0.020); model says *Q4 both flat* (0.121). DIFFERENT quadrant.
- **(b) within beats between.** Highest street: human *04_francis_road_leyton* (0.605), model *05_ladbroke_grove* (0.714). Lowest: human *03_oldhill_street_clapton* (0.000), model *08_beulah_road_thornton_heath* (0.000).
- **(c) investment without aesthetic gentrification (Oldhill Street).** Recent-investment rate: human 37.9%, model 48.3%. G density: human 0.000, model 0.545.
