-- ============================================================================
-- YOUR TASK 4 — reporting marts (schema mart), built from the core star schema {core}.
-- The runner replaces {core} with elt. The dashboard and the report read ONLY from these.
-- Every definition comes from docs/faculty_criteria_memo.md: write it down in
-- docs/metric_definitions.md (your Task 4 write-up) BEFORE you write the SQL.
-- ============================================================================
CREATE SCHEMA IF NOT EXISTS mart;

-- TODO 1. mart.assessment_pass_rates
--   academic_year, assessment_id, course_code, assessment_type, program_year,
--   learners_sat, mean_first_score, sd_first_score, first_attempt_pass_rate, final_pass_rate

-- TODO 2. mart.learner_year_progress   (one row per learner x academic year, with flag_for_advising)
--   learner_pid, cohort_year, campus, academic_year, assessments_sat, first_attempt_fails,
--   failed_osce_first_attempt, mean_first_attempt_score, flag_for_advising

-- TODO 3. mart.osce_campus_comparison
--   academic_year, assessment_id, campus, learners, mean_score, pass_rate   (first attempts only)

-- TODO 4. mart.examiner_calibration
--   examiner_id, ratings, mean_global_rating, mean_checklist_pct, z_score, calibration_flag
--   z_score = (examiner mean - overall mean) / (overall SD / sqrt(ratings)); |z| >= 3 is flagged

-- TODO 5. mart.course_evaluation_summary
--   course_code, academic_year, enrolled, responses, response_rate, mean_q1_objectives,
--   mean_q2_feedback_timely, mean_q3_workload, mean_q4_teaching, mean_q5_cultural_safety, q2_pct_agree

-- TODO 6. mart.comment_themes
--   course_code, academic_year, theme, mentions, share_of_mentions

-- TODO 7. mart.equity_first_attempt_pass   (apply the small-cell rule in docs/data_governance.md)
--   academic_year, dimension, group_value, learners, first_attempt_pass_rate, disclosure_status

-- TODO 8. mart.accreditation_scorecard   (academic year 2024-25, one row per target)
--   academic_year, metric_code, metric_description, value, comparison, target, status, detail,
--   standard_reference
