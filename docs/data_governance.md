# Data governance rules for this project

Learner assessment data is sensitive personal information, and in a medical school it sits close to health information. These rules are part of the project, not an extra. The JD asks for "sound judgment and discretion", knowledge of "healthcare data privacy standards", and the application of "Indigenous data sovereignty principles". This document is where you practise those.

## 1. Minimise and pseudonymise

- Names, emails and dates of birth **never** enter the analytics warehouse.
- Learner IDs are replaced with a **salted hash** (`learner_pid`). The salt is a secret kept in `.env` and is never committed to Git.
  *Why salted?* Learner IDs follow a predictable pattern (`NB-2024-0001` ...). Without a salt, anyone could hash every possible ID and reverse the pseudonyms.
- Date of birth becomes an **age band**, which keeps the analytic value and reduces the risk of re-identifying someone.
- The link between real IDs and pseudonyms (the **crosswalk**) lives in a **separate file** (`warehouse/restricted_crosswalk.duckdb`) with separate access. Only academic advisors and the data steward use it, for example to contact learners flagged for advising.
- Pseudonymised data is **not anonymous**: a combination such as "the only Mature Learner on the Rural campus in 2022" can still identify a person. Hence rule 2.

## 2. Small-cell suppression

- Never publish a count, rate or average for a group of **fewer than 10 learners**. Show "Suppressed (n<10)" instead.
- Watch for **complementary disclosure**: if a total and all but one subgroup are shown, the hidden subgroup can be worked out by subtraction. Suppress a second cell, or combine groups.

## 3. Indigenous data

- Indigenous identity is used **only** where the learner self-identified **and** consented (`indigenous_data_consent = Y`). Everyone else is "Not available". Never infer identity from the admission route.
- Work in partnership with the **Indigenous Health Stewardship team**. Any analysis or report about Indigenous learners is reviewed with them **before** release, and they help decide whether and how it is shared.
- Follow recognised principles: the **CARE Principles for Indigenous Data Governance** (Collective benefit, Authority to control, Responsibility, Ethics), and in Canada, the First Nations principles of **OCAP®** (Ownership, Control, Access, Possession).
- Use **strengths-based framing**. Describe system factors (supports, access, curriculum, racism in the learning environment), never a group "deficit". Compare against the school's own goals, not just against non-Indigenous learners.

## 4. Responding to data requests

- Ask **what decision the data will support**, and give the minimum data needed for it.
- Identifiable data goes only to people whose role needs it (for example, advisors for their own advisees), through approved channels.
- If a request conflicts with these rules, say no politely, explain why, and offer a safe alternative (aggregate figures, a suppressed table, or a referral to the data steward). See `data_requests.md`.

## 5. Security basics

- `.env`, the crosswalk and any key files are listed in `.gitignore`. Check `git status` before every commit.
- Cloud sign-in uses `gcloud auth application-default login` (no key files to leak).
- Only the pseudonymised warehouse and the marts go to the cloud. The crosswalk never does.
