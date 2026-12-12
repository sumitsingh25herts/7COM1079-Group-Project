# ============================================================
# 7COM1079-0901-2026 — Team Research and Development Project
# Group Project Report: undernourishment and life expectancy
# Group ID: [GROUP ID]        Dataset number: [DATASET NUMBER]
# Data: 03-DATA/life expectancy.csv (174 countries, 2001-2019)
# RQ: Is there an association between the prevalence of
#     undernourishment (%) and life expectancy at birth (years)?
# Authors: [GROUP MEMBERS]
# R version: 4.6.1
# tidyverse component versions: dplyr, tidyr, ggplot2 (see sessionInfo)
# Date: 13 December 2026
# Run from the project root: Rscript Analysis/Analysis.R
# ============================================================

suppressPackageStartupMessages({
  library(dplyr)
  library(tidyr)
  library(ggplot2)
})

# ------------------------------------------------------------
# 1. Load and inspect the data (the original CSV is never edited)
# ------------------------------------------------------------
data_path <- file.path("03-DATA", "life expectancy.csv")
stopifnot(file.exists(data_path))

raw <- read.csv(data_path, check.names = FALSE, stringsAsFactors = FALSE)

cat("Raw dimensions (rows x columns):", nrow(raw), "x", ncol(raw), "\n")
cat("Countries:", length(unique(raw$`Country Name`)),
    "| Years:", min(raw$Year), "-", max(raw$Year), "\n")
cat("\nColumn names:\n")
print(names(raw))

# ------------------------------------------------------------
# 2. Rename variables in code only.
#    The original column is misspelled "Prevelance of Undernourishment";
#    the spelling is preserved here so the script documents it.
# ------------------------------------------------------------
dat <- raw %>%
  rename(
    life_exp_years       = `Life Expectancy World Bank`,
    undernourishment_pct = `Prevelance of Undernourishment`,
    income_group         = IncomeGroup
  )

# ------------------------------------------------------------
# 3. Missingness audit
# ------------------------------------------------------------
missing_table <- dat %>%
  summarise(across(
    c(life_exp_years, undernourishment_pct),
    list(n_missing = ~sum(is.na(.x)),
         pct_missing = ~round(100 * mean(is.na(.x)), 1))
  ))
cat("\nMissingness in the two analysis variables:\n")
print(missing_table)

countries_no_life <- dat %>%
  group_by(`Country Name`) %>%
  summarise(n_life = sum(!is.na(life_exp_years)), .groups = "drop") %>%
  filter(n_life == 0)
cat("\nCountries with no life-expectancy observations:",
    nrow(countries_no_life), "\n")
print(countries_no_life$`Country Name`)

# ------------------------------------------------------------
# 4. Country-level analysis dataset.
#    One row per country: mean over 2001-2019. This removes the
#    pseudo-replication caused by 19 repeated country-year rows.
# ------------------------------------------------------------
analysis_df <- dat %>%
  group_by(`Country Name`, Region, income_group) %>%
  summarise(
    life_exp_years       = mean(life_exp_years, na.rm = TRUE),
    undernourishment_pct = mean(undernourishment_pct, na.rm = TRUE),
    .groups = "drop"
  ) %>%
  filter(!is.na(life_exp_years), !is.na(undernourishment_pct))

stopifnot(nrow(analysis_df) == 138)   # guard against silent data changes

cat("\nAnalysis sample:", nrow(analysis_df), "countries\n")
cat("Unit of analysis: country mean, 2001-2019\n")

# ------------------------------------------------------------
# 5. Descriptive statistics (analysis sample)
# ------------------------------------------------------------
desc <- tibble::tibble(
  variable = c("Life expectancy (years)", "Undernourishment (%)"),
  n        = c(nrow(analysis_df), nrow(analysis_df)),
  mean     = c(mean(analysis_df$life_exp_years),
               mean(analysis_df$undernourishment_pct)),
  sd       = c(sd(analysis_df$life_exp_years),
               sd(analysis_df$undernourishment_pct)),
  median   = c(median(analysis_df$life_exp_years),
               median(analysis_df$undernourishment_pct)),
  iqr      = c(IQR(analysis_df$life_exp_years),
               IQR(analysis_df$undernourishment_pct)),
  min      = c(min(analysis_df$life_exp_years),
               min(analysis_df$undernourishment_pct)),
  max      = c(max(analysis_df$life_exp_years),
               max(analysis_df$undernourishment_pct))
) %>%
  mutate(across(where(is.numeric), ~round(.x, 2)))
cat("\nDescriptive statistics (country means):\n")
print(as.data.frame(desc))

cat("\nDescriptive statistics by income group:\n")
by_income <- analysis_df %>%
  group_by(income_group) %>%
  summarise(
    n = n(),
    mean_life  = round(mean(life_exp_years), 1),
    sd_life    = round(sd(life_exp_years), 1),
    mean_under = round(mean(undernourishment_pct), 1),
    sd_under   = round(sd(undernourishment_pct), 1),
    .groups = "drop"
  )
print(as.data.frame(by_income))

# ------------------------------------------------------------
# 6. Assumption checks
# ------------------------------------------------------------
cat("\n--- Normality: Shapiro-Wilk tests ---\n")
print(shapiro.test(analysis_df$life_exp_years))
print(shapiro.test(analysis_df$undernourishment_pct))

cat("\nMost extreme countries (retained in the analysis):\n")
print(as.data.frame(
  analysis_df %>%
    arrange(desc(undernourishment_pct)) %>%
    select(`Country Name`, income_group, undernourishment_pct, life_exp_years) %>%
    head(5)
))

# ------------------------------------------------------------
# 7. Hypothesis tests
# ------------------------------------------------------------
cat("\n--- Primary test: Pearson product-moment correlation ---\n")
pearson_test <- cor.test(analysis_df$undernourishment_pct,
                         analysis_df$life_exp_years,
                         method = "pearson")
print(pearson_test)

cat("\n--- Robustness check: Spearman rank correlation ---\n")
# Ties in undernourishment mean an exact p-value is unavailable;
# the asymptotic p-value is reported and this is noted in the report.
spearman_test <- suppressWarnings(
  cor.test(analysis_df$undernourishment_pct,
           analysis_df$life_exp_years,
           method = "spearman")
)
print(spearman_test)

cat("\n--- Effect size and slope: linear model ---\n")
model <- lm(life_exp_years ~ undernourishment_pct, data = analysis_df)
print(summary(model))
cat("\n95% confidence intervals for the model coefficients:\n")
print(confint(model))

