# HargaIQ — Malaysia Price Intelligence

Independent portfolio data product using official Malaysian KPDN/DOSM PriceCatcher data. Editorial visual design: ivory canvas, dark ink, restrained terracotta/teal, Georgia headings and readable functional controls. It is neither a government service nor a live checkout quote.

## Start on Mac

```sh
cd "$HOME/Projects/HargaIQ"
./run.sh
```

Open `http://127.0.0.1:8143/`. If the session preview is already running, open the link only. This initial release is local; no paid APIs, sign-in, production claims or public publishing. Dependencies are in `requirements.lock.txt`.

## Four analytical views
- Market brief: item/pack, state and district filters; daily median and interquartile range of observed premises; cross-district comparison on the exact date; premise ranking; CSV download.
- Basket lab: up to 12 exact item codes; latest common same date; equal one pack per item; complete-store ranking only; lowest split-store theoretical total, excluding transport and stock. No substitution or missing-price imputation.
- Forecast studio: compares weekly seasonal persistence and 28-day rolling median; four chronological non-overlapping 7-day holdouts; at least 14 comparable held-out days and at least 3 stores per observed day; chooses by historical MAE. Error band is empirical, not a calibrated interval. Origin is last observed date; dates now in the past are historical projections. Missing data stays missing. More complex ML is future work, not claimed implemented.
- Data room: snapshot integrity, source documentation and exclusions.

## Data architecture
Official [PriceCatcher](https://data.gov.my/data-catalogue/pricecatcher), [item lookup](https://data.gov.my/data-catalogue/lookup_item), [premise lookup](https://data.gov.my/data-catalogue/lookup_premise). Source CC BY 4.0, attribution to KPDN and DOSM. Six monthly Parquets (July–December 2026); downloaded December 26 with analysis cutoff December 25. Source metadata can change; records on Dec 26 were intentionally excluded to avoid using data after the cutoff. No claim of historical lookup metadata availability: lookup is the downloaded current snapshot.

`data/raw/manifest.json` stores URLs, file bytes and SHA256. DuckDB queries Parquet directly with bounded filters and parameter binding. Joins with the official reference tables; unknown ID or invalid price excluded; daily duplicates are collapsed to a store-level median before region aggregation. Historical sample composition may vary. No inflation conclusion from PriceCatcher; use DOSM CPI for inflation analysis.

Raw 10,128,525 records; 9,933,847 eligible; 38,442 after cutoff, 156,236 unmatched lookup, zero invalid-price rows on or before cutoff. 16 states/FT, 2,182 observed premises, 329 observed items. July 1–Dec 25, 2026. This is a frozen snapshot, not live refresh.

## Reproducible checks
```sh
.venv/bin/python -m pytest tests -q
```

Default example, Pasir Puteh, standard chicken 1kg (Dec 24): 5 observed premises, median RM8.99. Same-date basket (chicken/cili merah/bawang putih, each 1kg): complete 5 premises, lowest RM23.17, theoretical split RM21.87. Baseline evaluation in this scope: 24 comparable held-out days; seasonal MAE RM0.2479, rolling median MAE RM0.69375, no independent external test or claim of production accuracy.

## Roadmap, not active in V1
Advanced ML (XGBoost with lagged and calendar features, rolling validation and separate held-out test); cost-optimisation quantities and travel penalties; FastAPI; local structured natural-language query; production hosting, optional Power BI. Do not claim these features until verified.
