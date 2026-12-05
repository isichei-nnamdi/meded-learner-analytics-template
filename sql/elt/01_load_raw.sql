-- ============================================================================
-- ELT step 1 — LOAD: land every source file in schema raw, UNCHANGED.
-- Everything is stored as text; only metadata columns are added
-- (source_row, loaded_at). No cleaning happens here.
-- {raw_dir} is replaced by the runner with the path to data/raw.
-- ============================================================================
CREATE SCHEMA IF NOT EXISTS raw;

CREATE OR REPLACE TABLE raw.sis_learners AS
SELECT row_number() OVER () AS source_row, now() AS loaded_at, *
FROM read_csv('{raw_dir}/sis_learners.csv', all_varchar = true, header = true);

CREATE OR REPLACE TABLE raw.lms_assessment_results AS
SELECT row_number() OVER () AS source_row, now() AS loaded_at, *
FROM read_csv('{raw_dir}/lms_assessment_results.csv', all_varchar = true, header = true);

CREATE OR REPLACE TABLE raw.course_evaluations AS
SELECT row_number() OVER () AS source_row, now() AS loaded_at, *
FROM read_csv('{raw_dir}/course_evaluations.csv', all_varchar = true, header = true);

CREATE OR REPLACE TABLE raw.assessment_catalogue AS
SELECT * FROM read_csv('{raw_dir}/assessment_catalogue.csv', header = true);

CREATE OR REPLACE TABLE raw.accreditation_targets AS
SELECT * FROM read_csv('{raw_dir}/accreditation_targets.csv', header = true);

-- The OSCE export is one nested JSON document: keep it whole, as JSON.
CREATE OR REPLACE TABLE raw.osce_export AS
SELECT now() AS loaded_at, json AS document
FROM read_json_objects('{raw_dir}/osce_station_results.json', format = 'unstructured', maximum_object_size = 67108864);
