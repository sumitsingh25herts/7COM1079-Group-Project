#!/usr/bin/env python3
"""Render the report, compute TOC page numbers, rebuild, and re-render."""

import json
import os
import re
import subprocess

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "report")
DOCX = os.path.join(REPORT, "7COM1079_Group_Report.docx")
PDF = os.path.join(REPORT, "7COM1079_Group_Report.pdf")
MAP = os.path.join(REPORT, "page_map.json")
SOFFICE = "/opt/homebrew/bin/soffice"

TOC_ITEMS = [
    "1. Introduction",
    "1.1 Problem statement and research motivation",
    "1.2 The data set",
    "1.3 Research question",
    "1.4 Null hypothesis and alternative hypothesis (H0/H1)",
    "2. Background research",
    "2.1 Research papers (at least 3 relevant to your topic / DS)",
    "2.2 Why RQ is of interest",
    "3. Visualisation",
    "3.1 Appropriate graphs for the RQ output of an R script",
    "3.2 Additional information relating to understanding the data",
    "3.3 Useful information for the data understanding",
    "4. Analysis",
    "4.1 Statistical test used to test the hypotheses and output",
    "4.2 The null hypothesis is rejected based on the p-value",
    "5. Evaluation – group’s experience at 7COM1079",
    "5.1 What went well",
    "5.2 Points for improvement",
    "5.3 Group’s time management",
    "5.4 Project’s overall judgement",
    "5.5 Note any changes to group since original allocation",
    "5.6 Comment on the GitHub log output",
    "6. Conclusions",
    "6.1 Results explained",
    "6.2 Interpretation of the results",
    "6.3 Reasons and/or implications for future work, limitations",
    "Reference list",
    "Appendix A: R code used for analysis and visualisation",
    "Appendix B: GitHub log output",
]


def build():
    subprocess.run(["python3", os.path.join(REPORT, "build_report.py")],
                   cwd=ROOT, check=True)


def render():
    subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf",
                    "--outdir", REPORT, DOCX],
                   cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def compute_map():
    doc = fitz.open(PDF)
    pages = [norm(p.get_text()) for p in doc]
    page_map = {}
    toc_index = next((i for i, t in enumerate(pages)
                      if "Table of Contents" in t), 0)
    start = toc_index + 1
    for item in TOC_ITEMS:
        needle = norm(item)
        found = None
        for i in range(start, len(pages)):
            if needle in pages[i]:
                found = i + 1
                break
        if found is None:
            # fall back to a shorter prefix (headings may wrap)
            short = needle[:45]
            for i in range(start, len(pages)):
                if short in pages[i]:
                    found = i + 1
                    break
        if found is None:
            raise RuntimeError(f"Could not locate TOC item: {item}")
        page_map[item] = found
        start = found - 1
    return page_map


build()
render()
page_map = compute_map()
with open(MAP, "w", encoding="utf-8") as fh:
    json.dump(page_map, fh, ensure_ascii=False, indent=2)
print("Page map:")
for k, v in page_map.items():
    print(f"  {v:>2}  {k}")
build()
render()
print("Final PDF:", PDF)
