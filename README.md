# 7COM1079 Group Project — Undernourishment and Life Expectancy

**Group ID:** [GROUP ID]  
**Dataset number:** [DATASET NUMBER]  
**Module:** 7COM1079-0901-2026 — Team Research and Development Project

## Research question

Across 174 countries between 2001 and 2019, is there a statistically significant
association between the prevalence of undernourishment (%) and life expectancy at
birth (years)?

## Repository contents

```
├── 03-DATA/life expectancy.csv      Original dataset (unchanged)
├── Analysis/Analysis.R              Complete, reproducible analysis script
├── figures/                         Figures exported by Analysis.R (300 dpi)
├── Rscript.log                      Console output from a clean run
├── report/                          Report build script and final submission files
└── README.md
```

## Reproducing the analysis

Requirements: R 4.6.1 with the tidyverse components `dplyr`, `tidyr` and
`ggplot2` (plus base R).

From the project root:

```bash
Rscript Analysis/Analysis.R > Rscript.log 2>&1
```

The script loads the CSV without editing it, audits missingness, averages each
country over 2001–2019 (one row per country, n = 138), reports descriptive
statistics and assumption checks, runs Pearson and Spearman correlations and a
linear model, and exports Figures 1–3 to `figures/` with `ggsave()`.

## Data

The CSV is a compiled panel of World Bank/WHO-type national indicators:
3,306 country-year rows, 174 countries, 2001–2019, 16 variables. The original
file is retained unchanged; all cleaning is performed in `Analysis.R`.
