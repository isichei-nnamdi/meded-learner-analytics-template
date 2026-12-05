-- ============================================================================
-- YOUR TASK 1: design the warehouse (star schema), DuckDB dialect.
-- Both pipelines run this file: the ETL with {schema} = etl, the ELT with {schema} = elt.
--
-- The table names, grains and column names below are FIXED (the pipelines insert into them).
-- YOUR decisions: data types, PRIMARY KEY, NOT NULL, UNIQUE and REFERENCES (foreign keys).
-- Be ready to explain every choice in the interview.
-- One table is done for you as an example.
-- ============================================================================
CREATE SCHEMA IF NOT EXISTS {schema};

-- Example (complete) ----------------------------------------------------------
CREATE OR REPLACE TABLE {schema}.dim_assessment (
    assessment_key     INTEGER PRIMARY KEY,          -- surrogate key
    assessment_id      VARCHAR NOT NULL UNIQUE,      -- natural/business key
    course_code        VARCHAR NOT NULL,
    course_name        VARCHAR NOT NULL,
    program_year       INTEGER NOT NULL,
    term               VARCHAR NOT NULL,
    assessment_type    VARCHAR NOT NULL,             -- MCQ | OSCE | WBA | Written
    pass_mark          DOUBLE  NOT NULL,
    competency_domain  VARCHAR NOT NULL,
    weight_in_course   DOUBLE  NOT NULL
);

-- TODO dim_learner — grain: one row per learner. No names, emails or dates of birth!
--   learner_key, learner_pid, cohort_year, campus, admission_route, indigenous_identity,
--   age_band_at_entry, enrolment_status, status_date
-- NOTE: create every dimension before the facts that reference it (foreign keys).

-- TODO fact_assessment_attempt — grain: one row per learner x assessment x attempt
--   learner_key, assessment_key, attempt, academic_year, assessed_on, score_pct,
--   is_excused, passed, migrated_score
--   Q: which columns must allow NULL, and why?

-- TODO fact_osce_station — grain: one row per learner x OSCE sitting x station
--   learner_key, assessment_key, attempt, exam_date, station_no, station_title, competency,
--   examiner_id, checklist_pct, global_rating

-- TODO fact_course_evaluation — grain: one row per anonymous survey response
--   response_id, course_code, academic_year, submitted_on, q1_objectives_clear, q2_feedback_timely,
--   q3_workload_manageable, q4_teaching_effective, q5_culturally_safe, overall_rating, comments
--   Q: why is there deliberately NO learner_key here?

-- TODO bridge_evaluation_theme — grain: one row per response x theme (many-to-many)
--   response_id, theme

-- TODO ref_accreditation_target
--   metric_code, metric_description, comparison, target, standard_reference

-- Given: quarantine table for rejected rows
CREATE OR REPLACE TABLE {schema}.dq_rejects (
    source  VARCHAR,
    reason  VARCHAR,
    record  VARCHAR       -- the offending row as JSON, kept so the data owner can fix it
);
