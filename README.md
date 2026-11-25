# Ethiopian International Employment Connection System (EIECS)
## 3rd Year Capstone Project, System Specification & Working Prototype

---

## 🏛️ Decoupled Three-Tier Architecture

The system is strictly organized into three distinct layers:

```
c:\3rd\3rd_year_ppt\EIECS\
│
├── 🎨 frontend/                     # PRESENTATION & USER INTERFACE LAYER
│   ├── templates/                   # Bootstrap 5 Responsive Web Templates
│   │   ├── base.html                # Master layout, navigation, dynamic multilingual switcher
│   │   ├── home.html                # Landing page, statistics & 4-pillar overview
│   │   ├── checker.html             # Requirement Simulator with Alternative Suggestions & Cost/Time Plan
│   │   ├── compare.html             # Multi-Country Side-by-Side Comparison Matrix
│   │   ├── tvet_directory.html      # Accredited TVET Institutes & Course Upgrading Directory
│   │   ├── job_board.html           # Verified legal overseas vacancies
│   │   ├── job_detail.html          # Detailed vacancy view & Contract Verification Checklist
│   │   ├── application_result.html  # Real-time application feedback & audit confirmation
│   │   ├── messages.html            # Candidate-Agency In-System Audited Chat Console
│   │   ├── pre_departure.html       # Migrant rights, cultural orientation & Consular hotlines
│   │   ├── contract_checklist.html  # The 7-point Contract Verification Checklist
│   │   ├── report_complaint.html    # MoLS Whistleblower Grievance Submission Portal
│   │   ├── report_success.html      # Grievance Ticket Confirmation
│   │   ├── agency_portal.html       # Licensed agencies & applicant tracking pipeline
│   │   └── admin_dashboard.html     # MoLS regulatory dashboard & complaint queue
│   ├── static/                      # Static assets & presentation deck
│   │   └── presentation.html        # Interactive in-browser slide deck (F=Fullscreen, N=Notes)
│   └── presentation/                # Academic presentation files
│       ├── EIECS_Presentation.pptx  # 18-Slide PowerPoint Presentation Deck (16:9, Speaker Notes)
│       ├── DEFENSE_SPEECH_GUIDE.md  # 10-12 Minute Spoken Script + Q&A Defense Prep
│       └── generate_ppt.py          # Script to regenerate presentation deck
│
├── ⚙️ backend/                      # APPLICATION & BUSINESS LOGIC LAYER
│   ├── manage.py                    # Django management CLI
│   ├── verify_backend.py            # Automated backend & engine verification tests (100% Passed)
│   ├── eiecs_core/                  # Core settings, routing & WSGI configuration
│   ├── accounts/                    # Auth & RBAC (JobSeeker, Agency, MoLS Admin)
│   ├── catalog/                     # Country rules, occupational requirements & TVET catalogs
│   ├── recruitment/                 # Vacancies, applications, contracts & complaints
│   └── checker/                     # Dynamic Requirement Checker & Readiness Score Engine
│       ├── engine.py                # Core evaluation algorithm (Hard vs Soft, Alternatives, Matchmaking)
│       └── views.py                 # Web views and REST API endpoints
│
├── 🗄️ database/                     # DATA STORAGE & PERSISTENCE LAYER
│   ├── eiecs_db.sqlite3             # Active SQLite database with seeded Ethiopian migration data
│   ├── eiecs_mysql_schema.sql       # Production MySQL 8.0 DDL script (tables, foreign keys, indexes)
│   ├── seed_data.py                 # Data seeding script for migration scenarios & TVET colleges
│   └── DATABASE_SCHEMA.md           # Data dictionary, ER diagram & 3NF normalization breakdown
│
├── run_eiecs_server.bat             # 1-Click Server Launcher
└── EIECS_Project_Proposal_and_Specification.md  # Full Proposal & SRS Specification
```

---

## 🚀 How to Run the Web Application

### Option 1: Double-Click
Double-click `run_eiecs_server.bat` in the project root.

### Option 2: Terminal
```powershell
cd c:\3rd\3rd_year_ppt\EIECS\backend
python manage.py runserver 127.0.0.1:8000
```

---

## 🌐 Complete Route Index

| Feature | URL | Description |
|---|---|---|
| **Home Portal** | `http://127.0.0.1:8000/` | Hero banner, metrics, 4-pillar overview & safety advisories |
| **Requirement Checker** | `http://127.0.0.1:8000/checker/` | Interactive requirement simulator with Alternative Suggestions |
| **Country Comparison** | `http://127.0.0.1:8000/compare/` | Side-by-side multi-country evaluation for target occupation |
| **TVET Skill Centers** | `http://127.0.0.1:8000/tvet/` | Accredited training colleges for closing prerequisite skill gaps |
| **Verified Jobs** | `http://127.0.0.1:8000/jobs/` | Accredited legal vacancies with contract filters |
| **Job Detail & Apply** | `http://127.0.0.1:8000/jobs/1/` | Job specification, Contract Verification Checklist & application flow |
| **Audited Messaging** | `http://127.0.0.1:8000/messages/` | In-system communication console between candidate and agency |
| **Pre-Departure Guide** | `http://127.0.0.1:8000/pre-departure/` | Migrant rights, cultural orientation & consular mission directory |
| **Contract Checklist** | `http://127.0.0.1:8000/contract-checklist/` | The 7 mandatory bilateral protective clauses |
| **Whistleblower Report**| `http://127.0.0.1:8000/report/` | MoLS grievance portal to report illegal fees or unlicensed brokers |
| **Licensed Agencies** | `http://127.0.0.1:8000/agencies/` | Directory of verified PEAs with license verification badges |
| **MoLS Regulator** | `http://127.0.0.1:8000/dashboard/` | Ministry console for auditing licenses, complaints & migration trends |
| **REST API** | `http://127.0.0.1:8000/api/check-requirements/` | JSON endpoint for external / mobile integrations |

---

## 🎓 Academic Defense Materials
- **PowerPoint Presentation:** Open `EIECS_Presentation.pptx` in Microsoft PowerPoint. View slide notes for the 10-minute presentation narrative.
- **Web Slides:** Open `frontend/static/presentation.html` in any browser to rehearse or deliver a slide presentation with live speaker notes toggle (<kbd>N</kbd>) and fullscreen (<kbd>F</kbd>).
- **Defense Handbook:** Refer to `DEFENSE_SPEECH_GUIDE.md` for spoken script transitions and expert answers to committee questions.
