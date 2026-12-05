-- ============================================================================
-- YOUR TASK 3b — build the star schema in schema elt from your staging views.
-- The runner has already created the empty elt.* tables from sql/schema_star.sql.
-- Insert dimensions before facts (foreign keys!).
-- ============================================================================

-- TODO INSERT INTO elt.dim_learner             ... FROM stg.learners
-- TODO INSERT INTO elt.dim_assessment          ... FROM raw.assessment_catalogue
--      (assessment_key = row_number ordered by program_year, assessment_id: the same rule as the ETL)
-- TODO INSERT INTO elt.fact_assessment_attempt ... FROM stg.assessment_attempts JOIN elt.dim_assessment
-- TODO INSERT INTO elt.fact_osce_station       ... FROM stg.osce_stations JOIN elt.dim_assessment
-- TODO INSERT INTO elt.fact_course_evaluation  ... FROM stg.course_evaluations
-- TODO INSERT INTO elt.bridge_evaluation_theme ... FROM stg.evaluation_themes
-- TODO INSERT INTO elt.ref_accreditation_target ... FROM raw.accreditation_targets
-- TODO INSERT INTO elt.dq_rejects (source, reason, record) — record = the raw row as JSON (to_json)

-- TODO CREATE OR REPLACE TABLE elt.dq_osce_reconciliation AS ...
--      LMS OSCE score vs mean station checklist %; keep rows that differ by more than 1 point.
--      Columns: learner_key, assessment_key, attempt, lms_score_pct, osce_platform_pct, difference
