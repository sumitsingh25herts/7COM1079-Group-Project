# Tejaswini Vajja — contribution record

**Role:** statistical analysis, assumption checks, interpretation.

## What I did

I checked the analysis script and the statistical output. The unit of analysis is
the country mean over 2001–2019, which gives 138 complete cases and avoids
pseudo-replication from 19 repeated country-years. I verified the Shapiro–Wilk
results (life expectancy W = 0.926; undernourishment W = 0.763; both p < 0.001),
which justified reporting Spearman's rank correlation alongside Pearson's r.
I checked the Pearson result (r = −0.712, 95% CI [−0.785, −0.618], p < 0.001),
the Spearman result (ρ = −0.806), and the linear model (slope = −0.598 years per
percentage point; R² = 0.506). I also checked that the reported values in
sections 4.1, 4.2 and 6.1 match `Rscript.log`, and that the interpretation uses
"association" rather than causal language.

## Evidence

- `Analysis/Analysis.R`
- `Rscript.log`
- Report sections 4.1, 4.2 and 6.1–6.2

## What I would do differently

I would add a sensitivity check excluding the most influential countries and
report it in the limitations.# Tejaswini Vajja — contribution record

**Role:** statistical analysis, assumption checks, interpretation.

## What I did

Replace this paragraph with your own account. Cover the Pearson and Spearman
tests, the Shapiro–Wilk checks, the linear model (R² and slope), and how you
checked that the reported numbers match `Rscript.log`.

## Evidence

- `Analysis/Analysis.R`
- `Rscript.log`
- Report sections 4.1, 4.2 and 6.1–6.2

## What I would do differently

Add one or two specific points.
