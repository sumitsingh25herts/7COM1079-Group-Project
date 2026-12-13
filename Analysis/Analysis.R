# ============================================================
# 7COM1079-0901-2026 — Team Research and Development Project
# Group Project Report: undernourishment and life expectancy
# Group ID: [GROUP ID]        Dataset number: [DATASET NUMBER]
# Data: 03-DATA/life expectancy.csv (174 countries, 2001-2019)
# RQ: Is there an association between the prevalence of
#     undernourishment (%) and life expectancy at birth (years)?
# Authors: Sumitkumar Singh, Gaurav Srivastava, Tejaswini Vajja, Chaitanya Vadlamudi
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

# ------------------------------------------------------------
# 8. Figures (exported with ggsave, never screenshots)
# ------------------------------------------------------------
dir.create("figures", showWarnings = FALSE)

# Keep income groups in a logical order for the legend
analysis_df <- analysis_df %>%
  mutate(income_group = factor(income_group,
    levels = c("Low income", "Lower middle income",
               "Upper middle income", "High income")))

# Figure 1: scatter plot with overall linear fit and 95% CI
fig1 <- ggplot(analysis_df,
               aes(x = undernourishment_pct, y = life_exp_years)) +
  geom_point(aes(colour = income_group), size = 2.2, alpha = 0.85) +
  geom_smooth(method = "lm", se = TRUE, colour = "black",
              linewidth = 1, aes(group = 1)) +
  scale_colour_viridis_d(option = "D", end = 0.85, name = "Income group") +
  scale_x_continuous(expand = expansion(mult = 0.05)) +
  scale_y_continuous(expand = expansion(mult = 0.05)) +
  labs(
    title = "Undernourishment and life expectancy across 138 countries",
    subtitle = "Country means, 2001-2019; black line is a linear fit with 95% confidence band",
    x = "Mean prevalence of undernourishment (% of population)",
    y = "Mean life expectancy at birth (years)",
    caption = "Source: life expectancy.csv. Each point is one country."
  ) +
  theme_minimal(base_size = 12) +
  theme(
    legend.position = c(0.18, 0.22),
    legend.background = element_rect(fill = "white", colour = "grey80"),
    plot.title = element_text(face = "bold"),
    panel.grid.minor = element_blank()
  )

ggsave("figures/fig1_scatter.png", fig1, width = 7, height = 5, dpi = 300)

# Figure 2: required supplement - histogram with normal-curve overlay
mean_life <- mean(analysis_df$life_exp_years)
sd_life   <- sd(analysis_df$life_exp_years)
sw_life   <- shapiro.test(analysis_df$life_exp_years)

fig2 <- ggplot(analysis_df, aes(x = life_exp_years)) +
  geom_histogram(aes(y = after_stat(density)), binwidth = 2,
                 fill = "grey80", colour = "black", linewidth = 0.3) +
  stat_function(fun = dnorm,
                args = list(mean = mean_life, sd = sd_life),
                colour = "#D55E00", linewidth = 1) +
  geom_vline(xintercept = mean_life, linetype = "dashed",
             colour = "#0072B2", linewidth = 0.8) +
  labs(
    title = "Distribution of mean life expectancy across 138 countries",
    subtitle = paste0("Bin width = 2 years; red curve = normal distribution; ",
                      "Shapiro-Wilk W = ", round(sw_life$statistic, 3),
                      ", p < 0.001"),
    x = "Mean life expectancy at birth (years)",
    y = "Density",
    caption = "Source: life expectancy.csv. Dashed line marks the sample mean."
  ) +
  theme_minimal(base_size = 12) +
  theme(
    plot.title = element_text(face = "bold"),
    panel.grid.minor = element_blank()
  )

ggsave("figures/fig2_histogram.png", fig2, width = 7, height = 5, dpi = 300)

# Figure 3 (optional context): boxplot of life expectancy by income group
fig3 <- ggplot(analysis_df,
               aes(x = income_group, y = life_exp_years, fill = income_group)) +
  geom_boxplot(width = 0.55, alpha = 0.8, outlier.shape = NA) +
  geom_jitter(width = 0.08, size = 1.4, alpha = 0.6, colour = "grey20") +
  scale_fill_viridis_d(option = "D", end = 0.85, guide = "none") +
  labs(
    title = "Life expectancy by World Bank income group",
    subtitle = "Country means, 2001-2019 (n = 138)",
    x = "Income group",
    y = "Mean life expectancy at birth (years)",
    caption = "Source: life expectancy.csv. Points show individual countries."
  ) +
  theme_minimal(base_size = 12) +
  theme(
    plot.title = element_text(face = "bold"),
    axis.text.x = element_text(angle = 15, hjust = 1),
    panel.grid.minor = element_blank()
  )

ggsave("figures/fig3_boxplot.png", fig3, width = 7, height = 5, dpi = 300)

# ------------------------------------------------------------
# 9. Reproducibility record
# ------------------------------------------------------------
cat("\n--- Session information ---\n")
print(sessionInfo())
