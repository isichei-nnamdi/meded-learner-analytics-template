# Source data guide

All six files in `data/raw/` are **synthetic**: Northbridge School of Medicine is a fictional school, and no row describes a real person. The data was extracted on **15 January 2026**, partway through the 2025-26 academic year. Academic years run from **1 August to 31 July** and are written `2024-25`.

Each file comes from a different system owned by a different team. That is why they disagree with each other.

---

## 1. `sis_learners.csv`: Student Information System (owner: Registrar)

One row per learner.

| Column | Meaning |
|---|---|
| `learner_id` | Official learner ID, format `NB-YYYY-NNNN` (YYYY = cohort year) |
| `first_name`, `last_name`, `email`, `date_of_birth` | **Direct identifiers.** Must not reach the analytics warehouse |
| `cohort_year` | Year the learner entered the 4-year programme (2022 to 2025) |
| `campus` | Teaching site: Main, North or Rural. Typed by hand, so spellings vary |
| `admission_route` | Standard, Rural Stream, Indigenous Admissions Pathway, Mature Learner |
| `indigenous_self_id` | Yes / No / Prefer not to say / blank |
| `indigenous_data_consent` | Y / N / blank. Whether a learner who self-identified agreed to that identity being used in analysis |
| `enrolment_status` | Active, Withdrawn, Leave of Absence |
| `status_date` | Date the status took effect (blank for Active) |

## 2. `lms_assessment_results.csv`: Learning Management System gradebook (owner: Medical Education Technology)

One row per learner per assessment attempt, as exported from the gradebook.

| Column | Meaning |
|---|---|
| `Student ID` | Learner ID as typed into the LMS |
| `Assessment` | Assessment code; should match `assessment_catalogue.csv` |
| `Assessment Type` | MCQ, OSCE, WBA (workplace-based assessment) or Written |
| `Attempt` | 1 = first sitting, 2 = remediation/retake |
| `Score`, `Max Score` | Raw mark and maximum mark |
| `Date Submitted` | Date the assessment was taken |

**Known issues reported by the LMS team** (there may be others; find them):
- The LMS was migrated in 2023. Some older records "look different".
- `EXC` in `Score` means the learner was **excused** (approved absence). This is not a fail.
- Learner IDs have been typed in more than one format over the years.
- A double export happened at least once.

## 3. `osce_station_results.json`: OSCE platform (owner: Clinical Skills Centre)

An **OSCE** (Objective Structured Clinical Examination) is a practical exam in which learners rotate through *stations*. At each station an examiner scores a checklist and gives an overall *global rating* (1 to 5). Nested JSON:

```
{ "exams": [ { "exam_code", "exam_date", "attempt",
               "stations": [ { "station_no", "station_title", "competency",
                               "results": [ { "candidate_id", "examiner_id",
                                              "checklist_score", "checklist_max", "global_rating" } ] } ] } ] }
```

**Business rule:** the OSCE mark in the LMS is the **mean checklist percentage across that learner's stations**. The two systems should therefore agree. The Clinical Skills Centre thinks a few records were edited in one system and not the other.

## 4. `course_evaluations.csv`: Course evaluation survey (owner: Evaluation & EQI team)

One row per **anonymous** survey response. There is no learner ID, by design.

| Column | Meaning |
|---|---|
| `response_id`, `course_code`, `academic_year`, `submitted_at` | |
| `q1_objectives_clear` ... `q5_learning_environment_culturally_safe` | 5-point Likert agreement. The survey tool changed, so answers appear as words (`Agree`) **and** numbers (`4`); `N/A` = not applicable |
| `overall_rating` | 1 to 5 |
| `comments` | Optional free text (qualitative data) |

## 5. `assessment_catalogue.csv`: Assessment catalogue (owner: Assessment & Academic Success)

The **reference list** of assessments, owned by the office you work in. Treat it as correct. It holds the pass mark, assessment type, programme year, term and competency domain of each assessment.

## 6. `accreditation_targets.csv`: Accreditation targets (owner: Associate Dean, Accreditation)

The metrics the school committed to monitor for accreditation, each with a target and the standard it supports.
