-- ============================================================================
-- YOUR TASK 3a — ELT TRANSFORM (staging): clean and type the raw tables with SQL ONLY.
-- Apply the SAME rules as your Python ETL, so 04_reconcile_etl_vs_elt.sql shows MATCH everywhere.
-- The runner sets the salt first:  SET VARIABLE pseudonym_salt = '...';  read it with getvariable('pseudonym_salt')
--
-- Useful DuckDB functions: trim, upper, lower, regexp_matches, regexp_extract, TRY_CAST,
-- try_strptime, coalesce, NULLIF, sha256, substr, row_number() OVER (...), from_json, unnest, contains
-- Tip: a MACRO is a reusable SQL function:
--   CREATE OR REPLACE MACRO stg.my_rule(x) AS CASE WHEN ... THEN ... END;
-- ============================================================================
CREATE SCHEMA IF NOT EXISTS stg;

-- TODO macro stg.norm_learner_id(x): 'nb20220042' / ' NB-2022-0042 ' -> 'NB-2022-0042', else NULL

-- TODO macro stg.academic_year(d): date -> '2024-25' (year starts 1 August)

-- TODO macro stg.likert(x): 'Strongly agree' or '5' -> 5 ... 'N/A' -> NULL

-- TODO view stg.learners
--   learner_key (row_number ordered by learner_id), learner_pid (first 16 chars of sha256(salt || learner_id)),
--   learner_id, first_name, last_name, email, cohort_year, campus, admission_route, indigenous_identity,
--   age_band_at_entry, enrolment_status, status_date

-- TODO view stg.lms_checked
--   every raw LMS row with its cleaned columns AND a reject_reason (NULL = keep).
--   Hint: work out the exact-duplicate test with row_number() OVER (PARTITION BY <all raw columns> ORDER BY source_row)
--   Hint: empty CSV cells arrive as NULL, not '' — think about what NULL = 'EXC' returns.

-- TODO view stg.assessment_attempts   (rows of stg.lms_checked you keep, in the fact table's shape)

-- TODO view stg.lms_rejects           (source, reason, source_row)

-- TODO view stg.osce_stations
--   raw.osce_export holds ONE JSON document. Flatten exams -> stations -> results.
--   Hint: from_json(document -> '$.exams', '<structure>') then unnest() three times.

-- TODO view stg.course_evaluations

-- TODO table stg.theme_keywords (theme, keyword) and view stg.evaluation_themes (response_id, theme)
--   Same coding frame as THEMES in your Python ETL.
