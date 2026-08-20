# London high streets: shopfront evidence and the limits of automated streetscape coding

Code, coding data and model outputs for an MSc dissertation submitted to the Centre for Advanced Spatial Analysis, UCL (module CASA0010), August 2026.

> **Dissertation title:** _Reading High-Street Change: Residential and Commercial Trajectories, Retail Streetscapes, and Vision–Language Model Transfer in London_
> **Author:** Tianyi Wen · **Supervisor:** Nicolas Palominos

The study asks two things. First, whether change in residential prices and change in commercial rateable value move together closely enough across London's high streets for one to proxy the other — across the 521 streets with sufficient data, they do not. Second, having used those two axes to select eight contrasting case streets and hand-coded all 310 shopfront units inside them, how much of that coding transfers to a vision–language model given the same codebook and the same images.

State of this repository at submission: tag [`v1.0-submission`](../../releases).

---

## Layout

```
data/            highstreet_MASTER_618.csv      Stage 1 street-level indicators for all 618 GLA high streets
boundaries/      GLA high street boundaries, raw and cleaned/dissolved (GeoPackage)
coding/          final manual coding sheet (310 units), street-level indicators, codebook
                 (v1.0 with the C6 v1.1 revision of 6 August 2026 recorded at the end)
reliability/     blind re-test workbooks, reliability results, C6 v1.0 → v1.1 revision record,
                 QA fixlist, and the adjudication log
model/           model predictions, run logs, agreement reports, and 1,836 archived raw responses
                 across six runs (core, markers, and four prompt experiments)
figures/         all ten dissertation figures, PNG and PDF at 300 dpi
scripts/         Stage 2 coding, model comparison, reliability analysis and figures
                 (Stage 1 is released as its derived dataset, data/highstreet_MASTER_618.csv,
                  rather than as a raw-to-result pipeline)
crop_manifest.csv   one row per unit: source photograph, crop box, dimensions, SHA-256
```

### `scripts/`

| Script | What it does |
|---|---|
| `hvci_crop_tool.py` | cuts one unit-level crop per shopfront from the field photographs; writes `crop_manifest.csv` |
| `hvci_zeroshot.py` | sends crops to the model under a fixed prompt; archives every raw response and a run log |
| `hvci_agreement.py` | κ, weighted κ, PABAK, AC1 and macro-F1 for the core variables |
| `hvci_markers_agreement.py` | the same for the low-prevalence G and D markers |
| `hvci_c6_experiment.py` | ordinal-anchor experiment on frontage condition |
| `hvci_c3_experiment.py` | brand-knowledge experiment on ownership form |
| `hvci_adjudicate.py`, `hvci_apply_corrections.py` | disagreement adjudication and the resulting corrections |
| `hvci_figures.py`, `hvci_figures_addon.py`, `hvci_fig41.py`, `hvci_fig56.py` | all dissertation figures |

## Running it

```bash
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export ANTHROPIC_API_KEY="..."                    # never hard-coded; read from the environment only
python scripts/hvci_agreement.py
python scripts/hvci_figures.py
```

Everything downstream of the model run — agreement statistics, experiments and figures — runs from the files in this repository with no API key and no network access. Only `hvci_zeroshot.py` calls the API, and re-running it needs the crops (see below).

## What is not here, and why

**Unit-level crops and field photographs are not redistributed.** The original streetscape photographs may contain incidental identifying information such as faces and vehicle registration plates, and the study's ethics screening was completed on the basis that they would not be published. `crop_manifest.csv` lists all 310 units with their source photograph, crop box, pixel dimensions and SHA-256 hash — 308 crops plus the two units for which no usable crop could be made, with the reason recorded — so the archived responses in `model/responses*/` can be checked against the exact inputs that produced them. The crops are available from the author on reasonable request.

This is a smaller loss than it looks. The model was accessed through a hosted API, so a re-run would not reproduce the original responses byte for byte even with the images in hand. What makes the model results auditable is the archive: every raw response, the SHA-256 of the prompt that produced it, and the run log recording model, image size and call timestamps. All of that is here.

The abandoned pilot project, the ONS postcode lookup and third-party publications used during the literature review are also excluded — the first is unrelated to the submitted work, the other two carry redistribution terms that are not mine to grant.

## Data sources

| Source | Use | Licence |
|---|---|---|
| GLA High Street boundaries | spatial frame, 618 streets | Open Government Licence v3.0 |
| HM Land Registry Price Paid Data | residential price axis, 2015–2019 vs 2024–2025 | OGL v3.0, contains HM Land Registry data © Crown copyright |
| VOA non-domestic rating lists, 2017 and 2026 | commercial rateable value axis | OGL v3.0 |
| ONS postcode / LSOA lookups, MHCLG IMD 2025 | geographic matching and case context | OGL v3.0 |
| Field photographs, July 2026 | shopfront coding | author's own, not redistributed |

Derived indicators in `data/` and `coding/` are the author's own work over those sources.

## Licence

Code is MIT (see `LICENSE`). The coding sheets, reliability workbooks and derived indicators are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — please cite the dissertation if you use them.
