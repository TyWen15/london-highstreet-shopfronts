# HVCI C6 anchoring experiment

- Units scored in every condition: **302**
- Six anchor units held out of all conditions: BEU_019, BEU_022, CAM_027, COM_009, COM_033, FRA_013
- C6 is ordinal: the primary statistic is **linearly weighted kappa**.
- Coder's own test-retest value: weighted **0.823**, unweighted 0.794. This is a repeatability benchmark, not a ceiling.
- Unit set: the 302 units common to all three conditions, with the six anchor units held out. The headline four-variable table in the results chapter uses all 308 units and therefore reports a slightly different C6 figure; both are correct for their own unit set.

## Headline

| Condition | What changed | Agreement | unweighted kappa | ratio | weighted kappa | Macro-F1 | 'fair' recall | 'fair' predicted |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `core` | C6 asked alongside C1, C2, C3 | 59.6% | 0.283 | 0.48 | **0.391** | 0.515 | 0.13 | 24 |
| `c6_plain` | C6 alone, same rule, no examples | 58.3% | 0.262 | 0.44 | **0.363** | 0.480 | 0.09 | 12 |
| `c6_anchored` | C6 alone, same rule, six worked examples | 59.6% | 0.285 | 0.45 | **0.372** | 0.510 | 0.13 | 19 |

The coder graded 126 of 302 units 'fair'. The column on the right is how many the model placed there.

## Grade distribution

| Grade | Human | `core` | `c6_plain` | `c6_anchored` |
|---|---:|---:|---:|---:|
| 1 good | 151 (50%) | 237 (78%) | 245 (81%) | 240 (79%) |
| 2 fair | 126 (42%) | 24 (8%) | 12 (4%) | 19 (6%) |
| 3 poor | 25 (8%) | 41 (14%) | 45 (15%) | 43 (14%) |

## `core` confusion matrix

| human \ model | 1 good | 2 fair | 3 poor | total |
|---|---:|---:|---:|---:|
| **1 good** | **144** | 6 | 1 | 151 |
| **2 fair** | 88 | **17** | 21 | 126 |
| **3 poor** | 5 | 1 | **19** | 25 |

| Grade | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 good | 151 | 237 | 0.61 | 0.95 | 0.74 |
| 2 fair | 126 | 24 | 0.71 | 0.13 | 0.23 |
| 3 poor | 25 | 41 | 0.46 | 0.76 | 0.58 |

## `c6_plain` confusion matrix

| human \ model | 1 good | 2 fair | 3 poor | total |
|---|---:|---:|---:|---:|
| **1 good** | **146** | 1 | 4 | 151 |
| **2 fair** | 93 | **11** | 22 | 126 |
| **3 poor** | 6 | . | **19** | 25 |

| Grade | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 good | 151 | 245 | 0.60 | 0.97 | 0.74 |
| 2 fair | 126 | 12 | 0.92 | 0.09 | 0.16 |
| 3 poor | 25 | 45 | 0.42 | 0.76 | 0.54 |

## `c6_anchored` confusion matrix

| human \ model | 1 good | 2 fair | 3 poor | total |
|---|---:|---:|---:|---:|
| **1 good** | **144** | 2 | 5 | 151 |
| **2 fair** | 90 | **17** | 19 | 126 |
| **3 poor** | 6 | . | **19** | 25 |

| Grade | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 good | 151 | 240 | 0.60 | 0.95 | 0.74 |
| 2 fair | 126 | 19 | 0.89 | 0.13 | 0.23 |
| 3 poor | 25 | 43 | 0.44 | 0.76 | 0.56 |

## Reading

- Asking C6 on its own rather than alongside three other variables moved kappa by **-0.028**. That is the cost, or otherwise, of bundling the questions.
- Adding six worked examples moved kappa by **+0.009** and recall on the middle grade from 0.09 to 0.13.

  Examples do not rescue the scale. The good/fair distinction resists transfer even when demonstrated, which points to the judgement itself rather than to how the rule was expressed.
