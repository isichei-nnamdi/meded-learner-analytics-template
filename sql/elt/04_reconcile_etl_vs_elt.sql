-- ============================================================================
-- ELT step 4 — RECONCILE: the Python ETL (schema etl) and the SQL ELT (schema elt)
-- implement the same rules. If they disagree, one of them has a bug.
-- Every row of the result should say status = 'MATCH'.
-- ============================================================================
CREATE OR REPLACE TABLE main.reconciliation_etl_vs_elt AS
WITH checks AS (
    SELECT 'dim_learner rows' AS check_name,
           (SELECT count(*) FROM etl.dim_learner)::DOUBLE AS etl_value,
           (SELECT count(*) FROM elt.dim_learner)::DOUBLE AS elt_value
    UNION ALL SELECT 'dim_learner pseudonyms identical',
           (SELECT count(*) FROM etl.dim_learner),
           (SELECT count(*) FROM etl.dim_learner e JOIN elt.dim_learner l USING (learner_pid, cohort_year, campus,
                admission_route, indigenous_identity, age_band_at_entry, enrolment_status))
    UNION ALL SELECT 'fact_assessment_attempt rows',
           (SELECT count(*) FROM etl.fact_assessment_attempt), (SELECT count(*) FROM elt.fact_assessment_attempt)
    UNION ALL SELECT 'fact_assessment_attempt sum(score_pct)',
           (SELECT round(sum(score_pct), 1) FROM etl.fact_assessment_attempt),
           (SELECT round(sum(score_pct), 1) FROM elt.fact_assessment_attempt)
    UNION ALL SELECT 'fact_assessment_attempt passes',
           (SELECT count(*) FILTER (WHERE passed) FROM etl.fact_assessment_attempt),
           (SELECT count(*) FILTER (WHERE passed) FROM elt.fact_assessment_attempt)
    UNION ALL SELECT 'fact_assessment_attempt excused',
           (SELECT count(*) FILTER (WHERE is_excused) FROM etl.fact_assessment_attempt),
           (SELECT count(*) FILTER (WHERE is_excused) FROM elt.fact_assessment_attempt)
    UNION ALL SELECT 'fact_osce_station rows',
           (SELECT count(*) FROM etl.fact_osce_station), (SELECT count(*) FROM elt.fact_osce_station)
    UNION ALL SELECT 'fact_course_evaluation rows',
           (SELECT count(*) FROM etl.fact_course_evaluation), (SELECT count(*) FROM elt.fact_course_evaluation)
    UNION ALL SELECT 'fact_course_evaluation sum(q2)',
           (SELECT sum(q2_feedback_timely) FROM etl.fact_course_evaluation),
           (SELECT sum(q2_feedback_timely) FROM elt.fact_course_evaluation)
    UNION ALL SELECT 'bridge_evaluation_theme rows',
           (SELECT count(*) FROM etl.bridge_evaluation_theme), (SELECT count(*) FROM elt.bridge_evaluation_theme)
    UNION ALL SELECT 'dq_rejects rows',
           (SELECT count(*) FROM etl.dq_rejects), (SELECT count(*) FROM elt.dq_rejects)
    UNION ALL SELECT 'dq_osce_reconciliation rows',
           (SELECT count(*) FROM etl.dq_osce_reconciliation), (SELECT count(*) FROM elt.dq_osce_reconciliation)
)
SELECT *, CASE WHEN etl_value IS NOT DISTINCT FROM elt_value THEN 'MATCH' ELSE 'MISMATCH' END AS status
FROM checks;
-- Look at it with: SELECT * FROM main.reconciliation_etl_vs_elt;
