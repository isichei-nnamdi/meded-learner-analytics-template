# Task 9: reports

The JD asks for "writing technical and statistical reports" **and** for making data "understandable and actionable by non-specialist audiences". Write both of these, for different readers, from the same analysis.

---

## A. Technical report (`reports/technical_report.md`, 4 to 6 pages)

**Reader:** the Associate Director, Data Science, and future analysts. They want to check, reproduce and extend your work.

1. **Purpose and questions.** Which questions from the faculty memo you answered.
2. **Data sources and lineage.** The six sources, their owners, the extract date, and a diagram of raw → staging → core → marts.
3. **Data quality.** Every problem you found, the rule you applied, and how many rows it affected (a table built from `dq_rejects` and `dq_osce_reconciliation`). Note what you sent back to each data owner.
4. **ETL vs ELT.** How each pipeline works, the reconciliation result, and when you would choose each approach.
5. **Metric definitions.** Link to your `docs/metric_definitions.md`.
6. **Methods.** Each statistical test, why you chose it (with its assumptions), and its effect size, not only the p-value.
7. **Results.** Tables and figures with captions.
8. **Limitations.** Synthetic data, observational before/after comparisons, small groups, an incomplete 2025-26 year, keyword-based qualitative coding.
9. **Governance.** Pseudonymisation, suppression, consent and stewardship review.
10. **Reproducibility.** The exact commands to rebuild everything from raw files.

## B. Executive brief (`reports/executive_brief.md`, ONE page)

**Reader:** the Associate Dean and the Program Committee. They have five minutes.

```
Title: the main finding as a sentence

Three findings (one or two sentences each, with one number each)
  1. ...
  2. ...
  3. ...

What we recommend
  - action, owner, by when

What we are watching
  - things below target but not yet conclusive (e.g., not statistically significant)

One chart (the one that best supports finding 1)

Footnote: data source, extract date, n, suppression rule
```

Rules for the brief: no jargon (say "the difference is too large to be chance", not "p < 0.001"), no more than one chart, and every recommendation names an owner.

---

## C. Your metric definitions (`docs/metric_definitions.md`, Task 4)

For each metric in the faculty memo, write:

| Field | Example |
|---|---|
| Name | First-attempt pass rate |
| Business question | Are learners meeting the standard the first time? |
| Definition | Learners with `passed = true` on attempt 1 ÷ learners with a non-excused attempt 1 |
| Grain / filters | Per assessment per academic year; excused attempts excluded |
| Source | `elt.fact_assessment_attempt` |
| Target | ≥ 85% (`ref_accreditation_target`) |
| Owner | Director, Assessment and Academic Success |
| Known caveats | Current year is incomplete; retakes after 15 Jan 2026 are missing |

This is the JD's "translating assessment, validation and evaluation criteria established by faculty into metrics and data definitions".
