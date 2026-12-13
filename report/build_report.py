#!/usr/bin/env python3
"""Build the 7COM1079 group report DOCX."""

import json
import os
import re
import subprocess

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT,
                            WD_TAB_LEADER)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
REPORT_DIR = os.path.join(ROOT, "report")
PAGE_MAP_PATH = os.path.join(REPORT_DIR, "page_map.json")
OUT = os.path.join(REPORT_DIR, "7COM1079_Group_Report.docx")

GROUP_ID = "[GROUP ID]"
DATASET_NO = "[DATASET NUMBER]"
MEMBERS = ("Sumitkumar Singh (ss25apl), Gaurav Srivastava (gs25ach), "
           "Tejaswini Vajja (tv25aal), Chaitanya Vadlamudi (cv25aaj)")
TITLE = ("Undernourishment and life expectancy: a 138-country panel analysis, "
         "2001–2019")

SECTIONS = []


def h1(num, title):
    SECTIONS.append(("h1", f"{num}. {title}" if num else title, None))


def h2(num, title):
    SECTIONS.append(("h2", f"{num} {title}", None))


def para(text):
    SECTIONS.append(("p", text, None))


def figure(path, caption, width_cm=15.2):
    SECTIONS.append(("fig", path, (caption, width_cm)))


def table(rows):
    SECTIONS.append(("table", rows, True))


# 1. Introduction -----------------------------------------------------------
h1("1", "Introduction")
h2("1.1", "Problem statement and research motivation")
para(
    "Life expectancy at birth differs by more than twenty years between the world’s "
    "poorest and richest countries: in this dataset, low-income countries average 56.4 "
    "years, compared with 78.6 years in high-income countries. Such gaps are not "
    "inevitable. They reflect differences in nutrition, infection, healthcare and "
    "material deprivation that are open to policy action. Undernourishment is a "
    "particularly plausible driver because inadequate energy and nutrient intake raises "
    "susceptibility to disease and child mortality, and it can be measured comparably "
    "across countries (Kabir, 2008; Djoumessi, 2022). The income gradient itself is well "
    "documented (Miladinov, 2020)."
)
h2("1.2", "The data set")
para(
    "The analysis uses a compiled panel of national indicators covering 174 countries "
    "from 2001 to 2019 (3,306 country-year observations; 16 variables). The two "
    "variables of interest are life expectancy at birth (years) and the prevalence of "
    "undernourishment (% of the population). Life expectancy is missing for 5.7% of "
    "country-years and undernourishment for 20.7%. After averaging each country over the "
    "period and retaining complete cases, 138 countries remain."
)
h2("1.3", "Research question")
para(
    "Across 174 countries between 2001 and 2019, is there a statistically significant "
    "association between the prevalence of undernourishment (%) and life expectancy at "
    "birth (years)?"
)
h2("1.4", "Null hypothesis and alternative hypothesis (H0/H1)")
para(
    "H0: ρ = 0. There is no association between the prevalence of undernourishment and "
    "life expectancy at birth across countries. H1: ρ ≠ 0. There is an association; the "
    "literature leads us to expect a negative one. A two-tailed Pearson correlation is "
    "used at α = 0.05. The unit of analysis is the country mean over 2001–2019, giving "
    "one observation per country and avoiding pseudo-replication from 19 repeated "
    "country-years. Spearman’s rank correlation is reported as a robustness check "
    "because both variables depart from normality."
)

# 2. Background -------------------------------------------------------------
h1("2", "Background research")
h2("2.1", "Research papers (at least 3 relevant to your topic / DS)")
para(
    "Cross-country research consistently links material deprivation, including "
    "malnutrition, to shorter lives. Djoumessi (2022) used a panel of African countries "
    "and found that malnutrition raised infant mortality and reduced life expectancy, "
    "providing direct support for a negative association. However, the study is "
    "regional, uses a different malnutrition measure, and cannot establish whether the "
    "relationship holds in high-income settings. Kabir (2008) analysed socioeconomic "
    "and health determinants across developing countries and showed that income, food "
    "availability and health conditions matter beyond GDP alone; its pre-2010 data "
    "therefore miss recent development gains and the post-2015 Sustainable Development "
    "Goal period. Hassan et al. (2016) used panel data to examine social-environmental "
    "determinants of life expectancy and demonstrated the value of a multi-determinant "
    "framework, but they did not isolate undernourishment, limiting causal attribution. "
    "More recently, Ummalla et al. (2022) examined sanitation and safe drinking water in "
    "100 countries and found strong effects on child mortality and life expectancy, "
    "confirming that environmental health pathways matter but leaving nutrition as a "
    "distinct, under-tested correlate. The indicators used here belong to the same family "
    "of World Bank/WHO national indicators as these studies, although no located paper "
    "analyses this exact compiled file."
)
h2("2.2", "Why RQ is of interest (research gap and future directions according to the literature)")
para(
    "The evidence base is dominated by regional samples (Djoumessi, 2022), older data "
    "(Kabir, 2008), or multi-determinant models in which undernourishment is one "
    "covariate among many (Hassan et al., 2016). What is missing is a recent, global, "
    "country-level estimate that focuses on undernourishment across both low- and "
    "high-income settings. This dataset is well suited to that task because it covers "
    "174 countries over 19 years and contains comparable national indicators. The "
    "analysis therefore offers a descriptive global benchmark rather than a causal "
    "estimate. Future work should use country fixed-effects or causal panel designs "
    "(Aanegola et al., 2022) and sex-disaggregated data."
)

# 3. Visualisation ----------------------------------------------------------
h1("3", "Visualisation")
h2("3.1", "Appropriate graphs for the RQ output of an R script (NOT a screenshot)")
para(
    "A scatter plot is the natural choice for a correlation RQ: it shows direction, "
    "strength, linearity and outliers between two continuous variables. Figure 1 "
    "presents country means with a linear fit and 95% confidence band. Figure 2 provides "
    "the required histogram with a normal-curve overlay to assess normality."
)
figure(
    os.path.join(FIG, "fig1_scatter.png"),
    "Figure 1. Association between mean undernourishment prevalence (%) and mean life "
    "expectancy at birth (years) across 138 countries, 2001–2019. Each point is a "
    "country mean; the black line is a linear fit with a 95% confidence band; colour "
    "indicates World Bank income group. Source: life expectancy.csv; produced in R.",
)
figure(
    os.path.join(FIG, "fig2_histogram.png"),
    "Figure 2. Distribution of mean life expectancy at birth (years) across 138 "
    "countries, 2001–2019, with a normal-curve overlay (red) and the sample mean "
    "(dashed). Bin width = 2 years. The left-skewed shape and the Shapiro–Wilk result "
    "show that normality is violated. Source: life expectancy.csv; produced in R.",
)
h2("3.2", "Additional information relating to understanding the data (optional)")
para(
    "Figure 1 shows a clear negative gradient, with the widest spread among low-income "
    "countries. Figure 2 shows that life expectancy is left-skewed, with a long lower "
    "tail, so the normal curve fits poorly below about 60 years. Figure 3 confirms the "
    "income gradient."
)
figure(
    os.path.join(FIG, "fig3_boxplot.png"),
    "Figure 3. Mean life expectancy at birth (years) by World Bank income group, "
    "2001–2019 (n = 138 countries). Boxes show the median and interquartile range; "
    "points show individual countries. Source: life expectancy.csv; produced in R.",
)
h2("3.3", "Useful information for the data understanding")
para(
    "Undernourishment ranges from 2.5% to 66.0% and life expectancy from 47.1 to 82.9 "
    "years. The relationship is broadly linear. Somalia (66.0%) and Lesotho (47.1 years) "
    "are influential but retained; Lesotho reflects HIV rather than hunger. "
    "Undernourishment is concentrated in low-income countries, which also have the "
    "lowest life expectancy."
)

# 4. Analysis ---------------------------------------------------------------
h1("4", "Analysis")
h2("4.1", "Statistical test used to test the hypotheses and output")
para(
    "Pearson’s product-moment correlation was used because both variables are "
    "continuous and the RQ concerns a linear association. Country means were analysed "
    "(n = 138) to avoid pseudo-replication. Shapiro–Wilk tests and histograms showed "
    "non-normality (life expectancy: W = 0.926, p < 0.001; undernourishment: "
    "W = 0.763, p < 0.001), so Spearman’s rank correlation is a robustness check. "
    "Pearson’s r = −0.712, 95% CI [−0.785, −0.618], t(136) = −11.81, p < 0.001; "
    "Spearman’s ρ = −0.806, p < 0.001; R² = 0.506."
)
h2("4.2", "The null hypothesis is rejected based on the p-value")
para(
    "H0 is rejected: the correlation is negative and statistically significant "
    "(p < 0.001). The slope is −0.598 years per percentage point of undernourishment "
    "(95% CI [−0.698, −0.498]), explaining 50.6% of between-country variance. Ten "
    "percentage points higher undernourishment predicts about six years lower life "
    "expectancy. This is consistent with Djoumessi (2022) and Kabir (2008). The "
    "confidence interval excludes zero and the Spearman estimate is stronger, so the "
    "conclusion does not depend on normality. However, this is an association between "
    "country averages, not proof of causation; unmeasured conflict, HIV and healthcare "
    "quality may confound it."
)

# 5. Evaluation -------------------------------------------------------------
h1("5", "Evaluation – group’s experience at 7COM1079")
h2("5.1", "What went well")
para(
    "The division of work was effective: analysis, visualisation, literature and editing "
    "were owned by different members and integrated through GitHub. Locking the research "
    "question early prevented drift, and building the R script before drafting meant "
    "every claim could be checked against output. The group met all internal gates, and "
    "peer review of drafts caught inconsistent numbers before submission."
)
h2("5.2", "Points for improvement")
para(
    "We should have tested the R installation and packages before the weekend, because "
    "setup problems cost time. The literature review started after the analysis, which "
    "compressed the time available to read critically and made the gap statement harder "
    "to refine. Commits were also uneven: work was committed in large batches rather than "
    "little and often, weakening the audit trail. Earlier, smaller commits would have "
    "made the contribution history clearer; we would also name one owner for final "
    "integration and proofreading."
)
h2("5.3", "Group’s time management")
para(
    "The plan allowed two days, but most writing happened in the final 24 hours. "
    "Analysis and figures were completed first, which protected the highest-weighted "
    "criteria, but the evaluation and reference list were rushed. A realistic buffer for "
    "integration and proofreading would have reduced last-minute changes."
)
h2("5.4", "Project’s overall judgement")
para(
    "The report meets the brief: a clear correlation RQ, a justified test with "
    "assumption checks and effect size, R-generated figures including the required "
    "histogram, and a critical literature base. The analysis is strongest; evaluation "
    "and formatting would benefit from more time. Overall, the output is of good to very "
    "good quality."
)
h2("5.5", "Note any changes to group since original allocation")
para("No changes were made to group membership after the original allocation.")
h2("5.6", "Comment on the GitHub log output")
para(
    "The GitHub log in Appendix B shows incremental, attributable commits for data "
    "preparation, analysis, figures, drafting and final checks. The repository is at "
    "https://github.com/sumitsingh25herts/7COM1079-Group-Project. The three most "
    "significant commits were:"
)
table([
    ["Commit message", "Broader impact"],
    ["3f4298e — Add data preparation, missingness audit and country-level aggregation",
     "Established the analytic sample (n = 138) and prevented pseudo-replication."],
    ["c071791 — Add Pearson and Spearman correlation tests and effect size",
     "Produced the inferential result, confidence interval, R² and slope."],
    ["18fbfdf — Add publication-quality figures with normal-curve overlay",
     "Delivered the rubric-critical visualisations, including the required histogram."],
])

# 6. Conclusions ------------------------------------------------------------
h1("6", "Conclusions")
h2("6.1", "Results explained")
para(
    "Across 138 countries, mean undernourishment prevalence and mean life expectancy at "
    "birth were strongly negatively correlated (r = −0.712, p < 0.001; ρ = −0.806). "
    "Undernourishment explained 50.6% of the variance in life expectancy, and each "
    "additional percentage point was associated with 0.60 fewer years of life "
    "expectancy. The result is robust to the non-normal distributions and to the choice "
    "of correlation coefficient."
)
h2("6.2", "Interpretation of the results")
para(
    "For the RQ, the answer is that there is a statistically significant negative "
    "association between undernourishment and life expectancy across countries. For the "
    "population, the magnitude is substantial: the fitted difference between low and "
    "high undernourishment settings is several years of life. This supports the view that "
    "nutrition is a meaningful correlate of population health and a plausible policy "
    "lever. It does not show that undernourishment causes shorter lives, and country-level "
    "associations cannot be applied to individuals (ecological fallacy)."
)
h2("6.3", "Reasons and/or implications for future work, limitations")
para(
    "The design is observational and cross-sectional after averaging, so causality "
    "cannot be inferred; unmeasured confounders such as conflict, healthcare quality and "
    "HIV remain. Missing data may bias the sample, and country means hide within-country "
    "inequality. Future work should use country fixed-effects panel models, "
    "sex-disaggregated data and causal designs such as policy shocks."
)

REFERENCES = [
    "Aanegola, R., Nakamura Sakai, S. and Kumar, N. (2022) ‘Longitudinal analysis of the determinants of life expectancy and healthy life expectancy: a causal approach’, *Healthcare Analytics*, 2, p. 100028. doi:10.1016/j.health.2022.100028.",
    "Djoumessi, Y.F. (2022) ‘The impact of malnutrition on infant mortality and life expectancy in Africa’, *Nutrition*, 103–104, p. 111760. doi:10.1016/j.nut.2022.111760.",
    "Hassan, F.A. et al. (2016) ‘Social environment determinants of life expectancy in developing countries: a panel data analysis’, *Global Journal of Health Science*, 9(5), p. 105. doi:10.5539/gjhs.v9n5p105.",
    "Kabir, M. (2008) ‘Determinants of life expectancy in developing countries’, *The Journal of Developing Areas*, 41(2), pp. 185–204. doi:10.1353/jda.2008.0013.",
    "Miladinov, G. (2020) ‘Socioeconomic development and life expectancy relationship: evidence from the EU accession candidate countries’, *Genus*, 76(1), p. 2. doi:10.1186/s41118-019-0071-0.",
    "Ummalla, M. et al. (2022) ‘The effect of sanitation and safe drinking water on child mortality and life expectancy: evidence from a global sample of 100 countries’, *Australian Economic Papers*, 61(4), pp. 778–797. doi:10.1111/1467-8454.12265.",
]

with open(os.path.join(ROOT, "Analysis", "Analysis.R"), encoding="utf-8") as fh:
    CODE = fh.read().rstrip("\n").split("\n")

with open(os.path.join(ROOT, "Rscript.log"), encoding="utf-8") as fh:
    LOG_LINES = fh.read().splitlines()
_log_start = next(i for i, line in enumerate(LOG_LINES)
                  if "--- Normality" in line)
_log_end = next(i for i, line in enumerate(LOG_LINES)
                if "Multiple R-squared" in line)
LOG_EXCERPT = []
_skip = False
for _line in LOG_LINES[_log_start:_log_end + 1]:
    if _line.startswith("Most extreme countries"):
        _skip = True
        continue
    if _line.startswith("--- Primary test"):
        _skip = False
    if not _skip:
        LOG_EXCERPT.append(_line)

GIT_LOG = subprocess.check_output(
    ["git", "log", "--pretty=format:%h  %ad  %an  %s",
     "--date=format:%d %b %Y %H:%M", "--graph", "--decorate", "--all"],
    cwd=ROOT, text=True,
).rstrip("\n").split("\n")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def set_font(run, name="Times New Roman", size=12, bold=None, italic=None,
             color=None):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_field(paragraph, instr):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    text = OxmlElement("w:instrText")
    text.set(qn("xml:space"), "preserve")
    text.text = instr
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for el in (begin, text, sep, end):
        run._r.append(el)


def add_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Page ")
    set_font(r, size=9, color=RGBColor(90, 90, 90))
    add_field(p, "PAGE")
    r = p.add_run(" of ")
    set_font(r, size=9, color=RGBColor(90, 90, 90))
    add_field(p, "NUMPAGES")


def shade(p, fill="F4F4F4"):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def rich(doc, text, size=12, spacing=1.5, align=None, after=6, indent=None,
         hanging=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = spacing
    pf.space_after = Pt(after)
    if align is not None:
        p.alignment = align
    if indent is not None:
        pf.left_indent = Cm(indent)
    if hanging is not None:
        pf.first_line_indent = Cm(-hanging)
    for part in re.split(r"(\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = p.add_run(part[1:-1])
            set_font(r, size=size, italic=True)
        else:
            r = p.add_run(part)
            set_font(r, size=size)
    return p


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(14)
    pf.line_spacing = 1.0
    r = p.add_run(text)
    set_font(r, size=9, italic=True, color=RGBColor(70, 70, 70))


def blank(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0


def toc_entry(doc, text, page, level=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Cm(15.6), WD_TAB_ALIGNMENT.RIGHT,
                              WD_TAB_LEADER.DOTS)
    pf.line_spacing = 1.15
    pf.space_after = Pt(3)
    pf.left_indent = Cm(0.6 if level else 0)
    r = p.add_run(text + "\t" + str(page))
    set_font(r, size=11, bold=(level == 0))


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.54)
section.bottom_margin = Cm(2.54)
section.left_margin = Cm(2.54)
section.right_margin = Cm(2.54)
section.different_first_page_header_footer = True

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

for name, size, before, after in [("Heading 1", 16, 18, 8),
                                  ("Heading 2", 13, 12, 4)]:
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.line_spacing = 1.15

add_footer(section)

header = section.header
header.is_linked_to_previous = False
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr = hp.add_run("7COM1079 Group Project Report")
set_font(hr, size=9, color=RGBColor(120, 120, 120))

first_header = section.first_page_header
first_header.is_linked_to_previous = False
for p in first_header.paragraphs:
    p.text = ""
first_footer = section.first_page_footer
first_footer.is_linked_to_previous = False
for p in first_footer.paragraphs:
    p.text = ""

# Cover
blank(doc)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("7COM1079-0901-2026 — Team Research and Development Project")
set_font(r, size=12, color=RGBColor(90, 90, 90))
blank(doc)
blank(doc)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run(TITLE)
set_font(r, size=24, bold=True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("A group project report submitted for the 7COM1079 assessment")
set_font(r, size=13, italic=True, color=RGBColor(80, 80, 80))
blank(doc)
blank(doc)
blank(doc)
for label, value in [("Group ID: ", GROUP_ID),
                     ("Dataset number: ", DATASET_NO),
                     ("Prepared by: ", MEMBERS)]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(label)
    set_font(r, size=12, bold=True)
    r = p.add_run(value)
    set_font(r, size=12)
blank(doc)
blank(doc)
blank(doc)
blank(doc)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("University of Hertfordshire")
set_font(r, size=14, bold=True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Hatfield, 2026")
set_font(r, size=12)

doc.add_page_break()

# TOC
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(12)
r = p.add_run("Table of Contents")
set_font(r, size=16, bold=True)

page_map = {}
if os.path.exists(PAGE_MAP_PATH):
    with open(PAGE_MAP_PATH, encoding="utf-8") as fh:
        page_map = json.load(fh)

TOC_ITEMS = [
    (0, "1. Introduction"),
    (1, "1.1 Problem statement and research motivation"),
    (1, "1.2 The data set"),
    (1, "1.3 Research question"),
    (1, "1.4 Null hypothesis and alternative hypothesis (H0/H1)"),
    (0, "2. Background research"),
    (1, "2.1 Research papers (at least 3 relevant to your topic / DS)"),
    (1, "2.2 Why RQ is of interest"),
    (0, "3. Visualisation"),
    (1, "3.1 Appropriate graphs for the RQ output of an R script"),
    (1, "3.2 Additional information relating to understanding the data"),
    (1, "3.3 Useful information for the data understanding"),
    (0, "4. Analysis"),
    (1, "4.1 Statistical test used to test the hypotheses and output"),
    (1, "4.2 The null hypothesis is rejected based on the p-value"),
    (0, "5. Evaluation – group’s experience at 7COM1079"),
    (1, "5.1 What went well"),
    (1, "5.2 Points for improvement"),
    (1, "5.3 Group’s time management"),
    (1, "5.4 Project’s overall judgement"),
    (1, "5.5 Note any changes to group since original allocation"),
    (1, "5.6 Comment on the GitHub log output"),
    (0, "6. Conclusions"),
    (1, "6.1 Results explained"),
    (1, "6.2 Interpretation of the results"),
    (1, "6.3 Reasons and/or implications for future work, limitations"),
    (0, "Reference list"),
    (0, "Appendix A: R code used for analysis and visualisation"),
    (0, "Appendix B: GitHub log output"),
]
for level, text in TOC_ITEMS:
    toc_entry(doc, text, page_map.get(text, "0"), level)

doc.add_page_break()

# Body
wordcount = []
for kind, value, extra in SECTIONS:
    if kind == "h1":
        doc.add_heading(value, level=1)
    elif kind == "h2":
        doc.add_heading(value, level=2)
    elif kind == "p":
        rich(doc, value)
        wordcount.append(value)
    elif kind == "fig":
        path, (cap, width_cm) = value, extra
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Cm(width_cm))
        caption(doc, cap)
    elif kind == "table":
        rows = value
        t = doc.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            for j, cell_text in enumerate(row):
                cell = t.cell(i, j)
                cell.text = ""
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(cell_text)
                set_font(r, size=9, bold=(i == 0))
        blank(doc)

# References
doc.add_page_break()
doc.add_heading("Reference list", level=1)
for ref in REFERENCES:
    rich(doc, ref, size=11, spacing=1.0, after=8, indent=0.75, hanging=0.75)

# Appendices
doc.add_page_break()
doc.add_heading("Appendices", level=1)
doc.add_heading("Appendix A: R code used for analysis and visualisation", level=2)
rich(doc, "The script below is the complete Analysis.R used to produce all results and "
          "figures. It was run from the project root with: Rscript Analysis/Analysis.R > "
          "Rscript.log 2>&1.")
for line in CODE:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    r = p.add_run(line if line else " ")
    set_font(r, name="Courier New", size=8)
    shade(p)

doc.add_page_break()
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(4)
r = p.add_run("Key output from Rscript.log")
set_font(r, size=11, bold=True)
for line in LOG_EXCERPT:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    r = p.add_run(line if line else " ")
    set_font(r, name="Courier New", size=7.5)
    shade(p)

doc.add_page_break()
doc.add_heading("Appendix B: GitHub log output", level=2)
rich(doc, "The log below was produced with: git log --pretty=format:'%h  %ad  %an  %s' "
          "--date=format:'%d %b %Y %H:%M' --graph --decorate --all")
rich(doc, "GitHub usernames: sumitsingh25herts (Sumitkumar Singh), Gauravsri1809 "
          "(Gaurav Srivastava), VajjaTejaswini4258 (Tejaswini Vajja), cv25aaj "
          "(Chaitanya Vadlamudi).")
for line in GIT_LOG:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    r = p.add_run(line if line else " ")
    set_font(r, name="Courier New", size=8)

body = " ".join(wordcount)
print("Assessed body word count:", len(re.findall(r"[A-Za-z0-9’'‑–-]+", body)))
doc.save(OUT)
print("Saved:", OUT)
