# Codebook revision R2 — ground-truth correction log

Generated 2026-08-07T02:14:51.

## Rule

For a unit not flagged as a wrong crop, and for each of C1, C2 and C3: if the blind re-code differs from the original code and lands on exactly the code the model produced, the original is corrected to that value. No other outcome yields a correction.

The rule was formulated after the adjudication was complete and is not pre-registered. It is applied mechanically and both corrected and uncorrected agreement figures are reported.

## Outcomes across C1, C2, C3

| Outcome | Instances |
|---|---:|
| original wrong (re-code matched model) | 4 |
| model wrong (re-code upheld original) | 5 |
| coder drift (model matched original) | 7 |
| undetermined (three different codes) | 2 |
| all three agree | 63 |
| skipped: wrong crop | 1 |

## Corrections applied (4)

| Unit | Variable | Original | Corrected | Model |
|---|---|---|---|---|
| Bou_024 | C2 | 10 | 03 | 03 |
| CAM_025 | C1 | 9 | 1 | 1 |
| CAM_025 | C3 | 9 | 1 | 1 |
| OLD_021 | C2 | 11 | 01 | 01 |

## Reproducing the two figures

```
python hvci_agreement.py                # pre-correction
python hvci_agreement.py --corrections  # post-correction
```
