-- ============================================================================
-- SQL INTERVIEW DRILLS (Task 6). Run against warehouse/northbridge.duckdb, schema elt.
-- Practise like a live-coding round: 10 minutes per question, talk through your approach
-- out loud, then check the edge cases (NULLs, ties, excused attempts, duplicates).
--
-- Open a SQL prompt with:  python -c "import duckdb; duckdb.connect('warehouse/northbridge.duckdb').sql('SELECT 1').show()"
-- or use the DuckDB CLI / VS Code DuckDB extension.
-- ============================================================================

-- Q1.  How many learners are there per campus and cohort?

-- Q2.  First-attempt pass rate per assessment in 2024-25, excused attempts excluded, lowest first.

-- Q3.  Learners who failed an assessment on the first attempt but passed it on a retake.

-- Q4.  Top 3 learners per campus by mean first-attempt score (ties share a rank).
--      Follow-up: RANK vs DENSE_RANK vs ROW_NUMBER — when does the choice change the answer?

-- Q5.  For each learner, the change in score from their previous first-attempt assessment (by date).

-- Q6.  Learners in the SIS with no assessment record at all.
--      Follow-up: why can NOT IN (subquery) silently return nothing?

-- Q7.  In the RAW LMS table, which learner/assessment/attempt combinations appear more than once
--      once learner IDs are normalised?
--      Follow-up: your answer has more rows than the 'exact duplicate row' rejects. Explain the difference.

-- Q8.  Share of evaluation responses with a written comment, per course.

-- Q9.  Median and interquartile range of first-attempt OSCE scores by campus.
--      Follow-up: how would you write this in BigQuery and in SQL Server?

-- Q10. Pivot: mean first-attempt OSCE score with campuses as columns and academic years as rows.

-- Q11. Year-over-year change in first-attempt pass rate for each assessment.

-- Q12. Learners flagged for advising in two consecutive academic years (use mart.learner_year_progress).

-- Q13. Examiners whose mean global rating is more than 0.5 points away from the overall mean.

-- Q14. For attempt 1, compute count(*), count(passed), avg(passed) and sum(passed)/count(*).
--      Why are they different, and which pass rate is correct?
