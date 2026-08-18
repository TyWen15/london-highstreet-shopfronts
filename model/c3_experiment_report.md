# HVCI C3 evidence-rule experiment

- Units scored in every condition: **308**
- Human intra-rater kappa for C3: **0.672** (the ceiling)
- The question is whether lifting the photos-only rule rescues C3. If it does, the problem is the evidence the codebook allows. If it does not, the problem is the category.

## Headline

| Condition | Rule | Agreement | kappa | % of ceiling | Collapsed kappa | 'regional/franchise' recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|
| `core` | with C1, C2, C6; photos-only | 82.8% | **0.488** | 73% | 0.554 | 0.05 | 0.06 |
| `c3_plain` | alone; photos-only | 77.3% | **0.431** | 64% | 0.501 | 0.05 | 0.07 |
| `c3_open` | alone; brand knowledge permitted | 82.5% | **0.528** | 79% | 0.601 | 0.32 | 0.28 |

## Distribution

| Grade | Human | `core` | `c3_plain` | `c3_open` |
|---|---:|---:|---:|---:|
| 1 independent | 237 | 261 | 233 | 245 |
| 2 national chain | 38 | 18 | 28 | 22 |
| 3 regional/franchise | 19 | 12 | 9 | 24 |
| 9 unclear | 14 | 17 | 38 | 17 |

## `core` confusion matrix

| human \ model | 1 | 2 | 3 | 9 | total |
|---|---|---|---|---|---|
| **1 independent** | **227** | . | 3 | 7 | 237 |
| **2 national chain** | 11 | **18** | 8 | 1 | 38 |
| **3 regional/franchise** | 18 | . | **1** | . | 19 |
| **9 unclear** | 5 | . | . | **9** | 14 |

| Grade | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 independent | 237 | 261 | 0.87 | 0.96 | 0.91 |
| 2 national chain | 38 | 18 | 1.00 | 0.47 | 0.64 |
| 3 regional/franchise | 19 | 12 | 0.08 | 0.05 | 0.06 |
| 9 unclear | 14 | 17 | 0.53 | 0.64 | 0.58 |

## `c3_plain` confusion matrix

| human \ model | 1 | 2 | 3 | 9 | total |
|---|---|---|---|---|---|
| **1 independent** | **209** | 5 | 1 | 22 | 237 |
| **2 national chain** | 8 | **20** | 7 | 3 | 38 |
| **3 regional/franchise** | 10 | 3 | **1** | 5 | 19 |
| **9 unclear** | 6 | . | . | **8** | 14 |

| Grade | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 independent | 237 | 233 | 0.90 | 0.88 | 0.89 |
| 2 national chain | 38 | 28 | 0.71 | 0.53 | 0.61 |
| 3 regional/franchise | 19 | 9 | 0.11 | 0.05 | 0.07 |
| 9 unclear | 14 | 38 | 0.21 | 0.57 | 0.31 |

## `c3_open` confusion matrix

| human \ model | 1 | 2 | 3 | 9 | total |
|---|---|---|---|---|---|
| **1 independent** | **219** | . | 10 | 8 | 237 |
| **2 national chain** | 10 | **20** | 8 | . | 38 |
| **3 regional/franchise** | 11 | 2 | **6** | . | 19 |
| **9 unclear** | 5 | . | . | **9** | 14 |

| Grade | Human n | Model n | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| 1 independent | 237 | 245 | 0.89 | 0.92 | 0.91 |
| 2 national chain | 38 | 22 | 0.91 | 0.53 | 0.67 |
| 3 regional/franchise | 19 | 24 | 0.25 | 0.32 | 0.28 |
| 9 unclear | 14 | 17 | 0.53 | 0.64 | 0.58 |

## Did the open condition draw on brand knowledge?

- Reasoning mentions recognition or a chain/franchise judgement in **255 of 308** units (83%).

Units the coder graded regional/franchise that the open condition still missed:

| Unit | Address | Model | Reasoning |
|---|---|---|---|
| BEU_032 | 52 beulah Rd | 1 | Dreamline Glazing appears to be a single-site independent glazing business, not a recognised national or regio |
| CAM_015 | 165 camberwell Rd | 2 | Cash Express Cheques Cashed is a recognised national UK chain of cheque-cashing shops with standardised fascia |
| CAM_019 | 108-110 camberwell Rd | 1 | Premier Learning appears to be an independent tuition centre (unrelated to the 'Premier' convenience store sym |
| FRA_019 | 98 francis Rd | 1 | Leyton Pharmacy is a locally-named independent pharmacy tied to a single high-street location, not a recognise |
| FRA_040 | 183A francis Rd | 1 | 'Blue Tit' is an independent café/coffee shop (with B Corporation certification) in Leyton, London, not a reco |
| HAT_006 | - | 1 | Landlord Certificates appears to be a single-site independent certification/inspection business, not a recogni |
| HAT_025 | 40 hatch lane | 1 | Dry Cleaners is a small independently branded local shop with 'Est. 1989' signage, indicating a single-site in |
| HAT_029 | - | 1 | Summit London Ltd appears to be an independent single-site building/refurbishment contractor, not a recognized |
| LAD_004 | - | 2 | Marsh & Parsons is a recognised national UK estate agency chain with standardised branding and fascia. |
| LAD_006 | 114 ladbroke Rd | 1 | Chana Chemist is a single-site independent pharmacy, not a recognised national or regional chain. |
| LAD_023 | - | 1 | Spivack Chemist appears to be an independently named single-site pharmacy rather than a recognised national ch |
| LAD_025 | - | 1 | Momo's appears to be a small independent Japanese & Korean street food shop rather than a recognised national  |
| OLD_023 | - | 1 | Green Light Pharmacy appears to be a single independent pharmacy (described as employee-owned) rather than a r |

## Reading

- Asking C3 on its own moved kappa by **-0.057**.
- Permitting brand knowledge moved kappa by **+0.098** and recall on the regional/franchise grade from 0.05 to 0.32.

  Brand knowledge helps but does not close the gap. The evidence rule is part of the problem and the category definition is the rest.
