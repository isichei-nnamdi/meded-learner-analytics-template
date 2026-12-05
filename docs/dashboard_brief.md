# Task 8: dashboard brief

**Audience:** the Director of Assessment, the Director of Evaluation & EQI, course directors and the Program Committee. They are **non-specialists**: they read charts, not tables of p-values.

**Tool:** the JD names **Power BI** and Tableau, so use **Power BI Desktop** (free, Windows) if you can. If you can't, use **Looker Studio** connected to the BigQuery tables from Task 5, or Tableau Public. Whichever you use, be ready to say how you would build the same thing in Power BI.

**Data:** run `python src/export_for_bi.py`, then load the CSVs from `reports/bi_exports/`. In Power BI use **Get data → Text/CSV**. Build every visual from the **marts**, never from raw data.

---

## Page 1: Accreditation scorecard (one screen, no scrolling)
- One card per metric in `accreditation_scorecard`, showing value, target and a status colour (met / not met).
- Show the `detail` text under each card, because it tells the reader *where* to look.
- Add a slicer for academic year if you extend the mart to several years.

## Page 2: Assessment outcomes
- Bar chart: first-attempt pass rate by assessment for the selected year, sorted, with a **target line at 85%**.
- Table: final pass rate after remediation.
- Line chart: first-attempt pass rate over academic years for a selected assessment.

## Page 3: Comparability across campuses
- Mean OSCE score by campus and academic year (`osce_campus_comparison`).
- A plain-language text box: "North campus scores are X points lower; this is statistically significant and is not explained by written-exam performance." Take the wording from your stats results.

## Page 4: Learner voice
- Response rate by course, with a 60% target line.
- Mean agreement per question by course, as a heatmap (matrix with conditional formatting).
- Comment themes by course (`comment_themes`): a 100% stacked bar or a matrix.

## Page 5: Examiner calibration (restricted audience)
- Dot plot of examiner mean global rating with the overall mean as a reference line.
- **Who should see this page?** Decide, and explain in your notes (examiner IDs are staff performance data).

**Not on the dashboard:** learner-level advising lists. Those go to advisors only, through the restricted crosswalk.

---

## Power BI measures to practise (DAX)

These are the kind of measures you may be asked to write or explain:

```dax
-- On a table loaded from assessment_pass_rates.csv
Sittings = SUM ( assessment_pass_rates[learners_sat] )

Weighted first-attempt pass rate =
DIVIDE (
    SUMX ( assessment_pass_rates, assessment_pass_rates[first_attempt_pass_rate] * assessment_pass_rates[learners_sat] ),
    [Sittings]
)

Below target = IF ( [Weighted first-attempt pass rate] < 0.85, "Below target", "On target" )

-- On course_evaluation_summary.csv
Overall response rate =
DIVIDE ( SUM ( course_evaluation_summary[responses] ), SUM ( course_evaluation_summary[enrolled] ) )
```

**Interview question:** why is `AVERAGE(first_attempt_pass_rate)` wrong as a total across assessments, and why is the weighted version right?
*(Answer: averaging rates gives a small assessment the same weight as a large one. Weight each rate by the number of learners who sat it.)*

## Design checklist
- Lead with the answer: the title says the finding ("North campus OSCE scores trail other sites"), not just the topic ("OSCE by campus").
- Use one highlight colour for things that need action, and grey for the rest.
- Every rate shows its denominator (n), or has it in the tooltip.
- Suppressed cells show "n<10", not a blank or a zero.
- Add a footnote on data currency: "Data extracted 15 Jan 2026; 2025-26 is incomplete".
- Check accessibility: colour is never the only signal, and labels are readable.
