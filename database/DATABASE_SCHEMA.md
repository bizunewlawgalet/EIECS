# EIECS Database Architecture & Data Dictionary
## Relational Design Specification (3NF Compliant)

This document describes the schema design, tables, relationships, and integrity rules for the **Ethiopian International Employment Connection System (EIECS)**.

---

## 1. Entity-Relationship Overview

```mermaid
erDiagram
    USERS ||--|| JOB_SEEKERS : profile_of
    USERS ||--|| AGENCIES : profile_of
    USERS ||--o{ AGENCIES : verifies
    
    COUNTRIES ||--o{ COUNTRY_REQUIREMENTS : defines
    JOB_CATEGORIES ||--o{ JOB_REQUIREMENTS : defines
    
    JOB_SEEKERS ||--o{ APPLICANT_DOCUMENTS : uploads
    JOB_SEEKERS ||--o{ APPLICATIONS : submits
    
    AGENCIES ||--o{ JOB_VACANCIES : publishes
    COUNTRIES ||--o{ JOB_VACANCIES : targets
    JOB_CATEGORIES ||--o{ JOB_VACANCIES : categorizes
    
    JOB_VACANCIES ||--o{ APPLICATIONS : receives
    APPLICATIONS ||--o{ REQUIREMENT_STATUS_RECORDS : audits
    
    JOB_SEEKERS ||--o{ COMPLAINTS : files
    AGENCIES ||--o{ COMPLAINTS : accused_in
```

---

## 2. Core Tables and Data Dictionary

### 2.1 `users`
Master authentication credentials and system role assignment.
| Column | Type | Nullable | Description |
|---|---|---|---|
| `id` | BIGINT PK | No | Auto-increment primary key |
| `username` | VARCHAR(150) | No | Unique login username |
| `email` | VARCHAR(254) | No | Unique verified contact email |
| `password` | VARCHAR(255) | No | Argon2 / PBKDF2 hashed password |
| `role` | ENUM | No | `JOB_SEEKER`, `AGENCY`, `ADMIN` |
| `phone_number` | VARCHAR(25) | Yes | Primary phone number |
| `is_active` | BOOLEAN | No | Account status flag |
| `date_joined` | DATETIME | No | Registration timestamp |

### 2.2 `job_seekers`
Comprehensive migrant demographic and occupational profile.
| Column | Type | Nullable | Description |
|---|---|---|---|
| `id` | BIGINT PK | No | Primary key |
| `user_id` | BIGINT FK | No | 1-to-1 link to `users(id)` |
| `full_name` | VARCHAR(150) | No | Official citizen full legal name |
| `age` | INT UNSIGNED | No | Candidate age (enforces country limits) |
| `gender` | ENUM | No | `MALE`, `FEMALE` |
| `education_level` | ENUM | No | `PRIMARY`, `SECONDARY`, `TVET`, `DIPLOMA`, `BACHELORS` |
| `years_experience`| INT UNSIGNED | No | Documented years in profession |
| `skills` | TEXT | Yes | Self-declared skills summary |
| `languages` | VARCHAR(255) | No | Languages spoken (e.g. Amharic, English, Arabic) |
| `passport_status` | ENUM | No | `VALID`, `EXPIRING_SOON`, `EXPIRED`, `NOT_ISSUED` |
| `passport_number` | VARCHAR(30) | Yes | Biometric passport identifier |

### 2.3 `agencies`
Registered and verified Private Employment Agencies (PEAs).
| Column | Type | Nullable | Description |
|---|---|---|---|
| `id` | BIGINT PK | No | Primary key |
| `user_id` | BIGINT FK | No | 1-to-1 link to `users(id)` |
| `agency_name` | VARCHAR(200) | No | Registered corporate business name |
| `license_number` | VARCHAR(100) | No | Unique Ministry of Labor & Skills license ID |
| `verification_status`| ENUM | No | `PENDING`, `VERIFIED`, `REJECTED`, `SUSPENDED` |
| `office_address` | VARCHAR(255) | No | Physical audit address in Ethiopia |
| `declared_fee_schedule`| TEXT | Yes | Declared fee policy (transparency mandate) |
| `verified_by_id` | BIGINT FK | Yes | Administrator ID who approved accreditation |
| `is_active_recruiter`| BOOLEAN | No | Posting permission (strictly locked if False) |

### 2.4 `country_requirements` & `job_requirements`
Dynamic rules engine tables decoupling policy criteria from code.
| Column | Type | Description |
|---|---|---|
| `country_id` / `job_category_id` | BIGINT FK | Destination or occupational category |
| `name` / `skill_name` | VARCHAR(150) | Criterion title (e.g., GAMCA Medical, Grade 3 License) |
| `is_mandatory` | BOOLEAN | **Hard Blocker** (True) vs **Soft Skill** (False) |
| `weight` | DECIMAL(3,2) | Factor weight for Readiness Score calculation (0.1 - 1.0) |
| `action_guidance` | VARCHAR(255) | Operational instructions / TVET guidance for missing items |

### 2.5 `applications`
Application pipeline tracking migrant lifecycle.
| Column | Type | Description |
|---|---|---|
| `id` | BIGINT PK | Primary key |
| `job_seeker_id` | BIGINT FK | Foreign key to `job_seekers(id)` |
| `job_id` | BIGINT FK | Foreign key to `job_vacancies(id)` |
| `status` | ENUM | `PENDING`, `UNDER_REVIEW`, `SHORTLISTED`, `APPROVED`, `REJECTED`, `COMPLETED` |
| `match_score` | DECIMAL(5,2)| Algorithmic candidate-to-job fit score |
| `readiness_at_submission`| DECIMAL(5,2)| Snapshot of candidate readiness at time of application |
| `rejection_reason`| TEXT | Mandatory logged reason if rejected by recruiter |

---

## 3. Database Normalization (Third Normal Form - 3NF)
- **1NF:** All attributes are atomic (no arrays or comma-delimited requirements stored inside job tables). Requirements are stored in relational children (`country_requirements`, `job_requirements`).
- **2NF:** All non-key attributes fully depend on the primary key. Job seeker profile attributes depend entirely on the surrogate key `job_seekers.id`.
- **3NF:** No transitive dependencies. Agency license status depends on the agency profile, not on individual vacancies. Country criteria depend on the country entity.
