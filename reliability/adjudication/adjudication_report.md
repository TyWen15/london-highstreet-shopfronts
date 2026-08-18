# HVCI blind adjudication report

- Units re-coded blind: **28**
- Withheld during re-coding: unit identifier, address, original codes, model codes.
- C6 was not re-coded (see the script docstring).

## Crops flagged as showing the wrong unit (1)

- `HAT_020` — 

These are excluded from the tables below: the disagreement is a referent error in the crop, not a coding error.

## Did the original code survive a blind second look?

Split by whether the model had agreed with the original code. The 'model agreed' group is the control: its change rate is the coder's own instability, independent of anything the model did.

| Variable | Group | Units | Original upheld | Changed |
|---|---|---:|---:|---:|
| C1 | model agreed | 24 | 23 (96%) | 1 (4%) |
| C1 | model disagreed | 3 | 2 (67%) | 1 (33%) |
| C2 | model agreed | 20 | 16 (80%) | 4 (20%) |
| C2 | model disagreed | 7 | 3 (43%) | 4 (57%) |
| C3 | model agreed | 26 | 24 (92%) | 2 (8%) |
| C3 | model disagreed | 1 | 0 (0%) | 1 (100%) |

## Where the model disagreed, who did the second look side with?

| Variable | Sided with model | Upheld original | Chose a third code |
|---|---:|---:|---:|
| C1 | 1/3 | 2/3 | 0/3 |
| C2 | 2/7 | 3/7 | 2/7 |
| C3 | 1/1 | 0/1 | 0/1 |

A second look that lands on the model's code, without ever having seen it, is independent evidence that the original code was wrong. A second look that upholds the original says the model was wrong.

## Unit by unit, where anything moved

| Unit | Address | Var | Original | Blind re-code | Model | Verdict |
|---|---|---|---|---|---|---|
| BEU_004 | 105A Parchmore Rd | C1 | 1 | 4 | 1 | coder drift (model matched original) |
| FRA_030 | 163A francis Rd | C1 | 4 | 4 | 1 | model wrong (re-code upheld original) |
| CAM_025 | 136 camberwell Rd | C1 | 9 | 1 | 1 | original wrong (re-code matched model) |
| COM_011 | - | C1 | 2 | 2 | 4 | model wrong (re-code upheld original) |
| COM_018 | 579 commercial Rd | C2 | 07 | 08 | 07 | coder drift (model matched original) |
| HAT_001 | - | C2 | 09 | 07 | 09 | coder drift (model matched original) |
| COM_022 | - | C2 | 15 | 11 | 15 | coder drift (model matched original) |
| COM_046 | 564 commercial Rd | C2 | 04 | 05 | 04 | coder drift (model matched original) |
| Bou_024 | 81 bounces Rd | C2 | 10 | 03 | 03 | original wrong (re-code matched model) |
| FRA_038 | - | C2 | 03 | 03 | 05 | model wrong (re-code upheld original) |
| LAD_030 | - | C2 | 04 | 10 | 07 | undetermined (three different codes) |
| OLD_021 | - | C2 | 11 | 01 | 01 | original wrong (re-code matched model) |
| CAM_035 | 162A camberwell Rd | C2 | 08 | 08 | 07 | model wrong (re-code upheld original) |
| FRA_003 | - | C2 | 03 | 01 | 06 | undetermined (three different codes) |
| OLD_025 | 57 oldhill St. | C2 | 07 | 07 | 10 | model wrong (re-code upheld original) |
| CAM_015 | 165 camberwell Rd | C3 | 3 | 9 | 3 | coder drift (model matched original) |
| BEU_004 | 105A Parchmore Rd | C3 | 1 | 2 | 1 | coder drift (model matched original) |
| CAM_025 | 136 camberwell Rd | C3 | 9 | 1 | 1 | original wrong (re-code matched model) |

### Ledger

| Verdict | Instances | Reading |
|---|---:|---|
| coder drift (model matched original) | 7 | Two independent judgements agree and the second look moved away. The model tracked the original better than the coder did. |
| model wrong (re-code upheld original) | 5 | The original survived an independent second look. The model erred. |
| original wrong (re-code matched model) | 4 | Two independent judgements against the original. Correctable. |
| undetermined (three different codes) | 2 | The codebook does not determine an answer. Not correctable. |

Instances where the model's code was corroborated by an independent judgement: **11**. Instances where it was contradicted: **5**. Undetermined: **2**.

## Intra-rater agreement, coding from crops

Original codes against the blind re-code, all usable units. Because the crop identifies the unit, the referent ambiguity that depressed the original 50-unit blind re-code does not apply here.

| Variable | n | Agreement |
|---|---:|---:|
| C1 | 27 | 92.6% |
| C2 | 27 | 70.4% |
| C3 | 27 | 88.9% |
