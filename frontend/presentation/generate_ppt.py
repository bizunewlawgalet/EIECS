import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette Definitions
    DARK_NAVY = RGBColor(15, 23, 42)      # #0F172A
    SLATE_BG = RGBColor(248, 250, 252)    # #F8FAFC
    CARD_BG = RGBColor(255, 255, 255)     # #FFFFFF
    TEXT_MAIN = RGBColor(30, 41, 59)      # #1E293B
    TEXT_MUTED = RGBColor(100, 116, 139)  # #64748B
    PRIMARY_EMERALD = RGBColor(16, 185, 129) # #10B981
    ACCENT_GOLD = RGBColor(245, 158, 11)  # #F59E0B
    BORDER_COLOR = RGBColor(226, 232, 240)# #E2E8F0
    WHITE = RGBColor(255, 255, 255)
    LIGHT_EMERALD = RGBColor(236, 253, 245)
    LIGHT_BLUE = RGBColor(239, 246, 255)
    BLUE_ACCENT = RGBColor(37, 99, 235)
    CORAL_RED = RGBColor(239, 68, 68)

    blank_layout = prs.slide_layouts[6]

    def add_header(slide, title_text, category_text="ETHIOPIAN INTERNATIONAL EMPLOYMENT CONNECTION SYSTEM (EIECS)"):
        # Header banner
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.733), Inches(1.1))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = PRIMARY_EMERALD

        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = DARK_NAVY
        p_title.space_before = Pt(4)

        # Thin accent line under header
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(0.04)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = BORDER_COLOR
        line.line.color.rgb = BORDER_COLOR

    def add_card(slide, left, top, width, height, title, items, badge_text=None, border_color=BORDER_COLOR, card_bg=CARD_BG, title_color=DARK_NAVY):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = card_bg
        card.line.color.rgb = border_color
        card.line.width = Pt(1.5)

        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.25)
        tf.margin_right = Inches(0.25)
        tf.margin_top = Inches(0.22)
        tf.margin_bottom = Inches(0.2)

        p0 = tf.paragraphs[0]
        if badge_text:
            p0.text = f"[{badge_text.upper()}]  {title}"
        else:
            p0.text = title
        p0.font.size = Pt(15)
        p0.font.bold = True
        p0.font.color.rgb = title_color
        p0.space_after = Pt(8)

        for item in items:
            p = tf.add_paragraph()
            p.text = f"•  {item}"
            p.font.size = Pt(12)
            p.font.color.rgb = TEXT_MAIN
            p.space_after = Pt(4)
            p.line_spacing = 1.15

        return card

    # ==================== SLIDE 1: TITLE SLIDE ====================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = DARK_NAVY
    bg1.line.fill.background()

    # Title card container
    t_box = s1.shapes.add_textbox(Inches(1.2), Inches(1.5), Inches(11.0), Inches(4.5))
    tf1 = t_box.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "3RD YEAR PROJECT PROPOSAL & SYSTEM SPECIFICATION"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_EMERALD

    p = tf1.add_paragraph()
    p.text = "Ethiopian International Employment\nConnection System (EIECS)"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.space_before = Pt(12)
    p.space_after = Pt(14)

    p = tf1.add_paragraph()
    p.text = "A One-Stop, Safe-Migration Platform Bridging Overseas Job Seekers,\nVerified Employment Agencies, and Regulatory Governance."
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(203, 213, 225)
    p.space_after = Pt(28)

    p = tf1.add_paragraph()
    p.text = "Core Pitch: Pre-screening requirements & combating illegal migration before departure."
    p.font.size = Pt(13)
    p.font.italic = True
    p.font.color.rgb = ACCENT_GOLD

    s1.notes_slide.notes_text_frame.text = (
        "Good morning / afternoon respected examiners and advisors. Today we present our 3rd-year project proposal: "
        "The Ethiopian International Employment Connection System (EIECS). This system tackles one of Ethiopia's most pressing "
        "socio-economic challenges: safe overseas migration, fraudulent agency exploitation, and labor mismatches."
    )

    # ==================== SLIDE 2: BACKGROUND & MOTIVATION ====================
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "Background & Motivation: The Reality of Overseas Migration")
    
    add_card(s2, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), 
             "National & Regional Context",
             [
                 "High aspiration among Ethiopian youth seeking overseas employment in the Middle East, Europe, and North America.",
                 "Overseas remittances represent a vital pillar of the national economy and individual household livelihoods.",
                 "The Ethiopian Ministry of Labor and Skills (MoLS) actively promotes legal, bilateral labor migration pathways.",
                 "Despite legal frameworks, information gaps drive many job seekers towards underground channels."
             ], badge_text="Macro Landscape", title_color=BLUE_ACCENT)

    add_card(s2, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0), 
             "Why Existing Solutions Fail",
             [
                 "Standard job portals treat overseas employment like standard domestic vacancies, ignoring visa & embassy mandates.",
                 "No country-specific requirement checking (passport validity, GAMCA medicals, attestations, language fluency).",
                 "Agencies spend up to 70% of intake time disqualifying applicants who do not meet basic host-country rules.",
                 "Zero public verification mechanisms for job seekers to confirm agency accreditation."
             ], badge_text="The Opportunity Gap", title_color=ACCENT_GOLD)

    s2.notes_slide.notes_text_frame.text = (
        "Emphasize the human and economic cost. Current portals treat international jobs like local listings, but international jobs "
        "have strict country-level legal barriers like medical tests, bilateral agreements, and contract certifications. EIECS fills this void."
    )

    # ==================== SLIDE 3: PROBLEM STATEMENT ====================
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "Problem Statement: Key Cracks in the Current Process")

    col_w = Inches(3.65)
    gap = Inches(0.38)
    h = Inches(4.9)
    top_pos = Inches(1.8)

    add_card(s3, Inches(0.8), top_pos, col_w, h,
             "Information Asymmetry",
             [
                 "Job seekers unaware of specific host country legal thresholds.",
                 "Different criteria between Dubai, Saudi Arabia, Qatar, Canada, etc.",
                 "No centralized guidance on required medical fitness, passports, or skills.",
                 "Confusion leads to delayed processing and wasted financial resources."
             ], badge_text="Problem 1", border_color=RGBColor(254, 202, 202))

    add_card(s3, Inches(0.8) + col_w + gap, top_pos, col_w, h,
             "Illegal Brokers & Trafficking",
             [
                 "Unlicensed local brokers ('delalas') exploit desperate applicants.",
                 "High vulnerability to extortion, contract fraud, and human trafficking.",
                 "Lack of transparency on legal recruitment fees.",
                 "Difficulties for victims to report abuse or fraudulent operators safely."
             ], badge_text="Problem 2", border_color=RGBColor(254, 202, 202))

    add_card(s3, Inches(0.8) + (col_w + gap)*2, top_pos, col_w, h,
             "Agency & Regulatory Strain",
             [
                 "Licensed agencies flooded with unqualified candidates.",
                 "No standardized digital pre-qualification prior to document submission.",
                 "Regulatory bodies have minimal real-time visibility into agency operations.",
                 "Dispute and complaint resolution is manual, slow, and paper-based."
             ], badge_text="Problem 3", border_color=RGBColor(254, 202, 202))

    s3.notes_slide.notes_text_frame.text = (
        "Walk the panel through the three problem pillars: the uninformed citizen, the predatory broker taking advantage of them, "
        "and the overwhelmed licensed agency/regulator. This clearly establishes the justification for the system."
    )

    # ==================== SLIDE 4: PROJECT OBJECTIVES ====================
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Project Objectives: General & Specific Goals")

    # General objective banner
    gen_box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.733), Inches(1.1))
    gen_box.fill.solid()
    gen_box.fill.fore_color.rgb = LIGHT_EMERALD
    gen_box.line.color.rgb = PRIMARY_EMERALD
    gtf = gen_box.text_frame
    gtf.margin_left = Inches(0.3)
    gtf.margin_top = Inches(0.18)
    p = gtf.paragraphs[0]
    p.text = "GENERAL OBJECTIVE"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_EMERALD
    p2 = gtf.add_paragraph()
    p2.text = "To establish a safe, transparent, and intelligent online platform connecting Ethiopian overseas job seekers with verified, licensed employment agencies while systematically educating and pre-screening them against host country requirements."
    p2.font.size = Pt(13)
    p2.font.bold = True
    p2.font.color.rgb = DARK_NAVY

    add_card(s4, Inches(0.8), Inches(3.1), Inches(5.65), Inches(3.8),
             "Specific Technical Objectives (1 - 4)",
             [
                 "1. Develop intuitive profiles with secure document repositories (passport, certificates, GAMCA reports).",
                 "2. Build a data-driven repository of destination country and occupational requirements.",
                 "3. Design the automated Requirement Checker engine with real-time status reporting.",
                 "4. Implement skill-to-job matching algorithms that rank candidate fitness."
             ], badge_text="System Core", title_color=BLUE_ACCENT)

    add_card(s4, Inches(6.85), Inches(3.1), Inches(5.65), Inches(3.8),
             "Specific Operational Objectives (5 - 8)",
             [
                 "5. Create agency licensing verification workflows preventing fake agency listings.",
                 "6. Provide transparent end-to-end application lifecycle tracking and in-app messaging.",
                 "7. Implement an evidence-based complaint submission and arbitration portal.",
                 "8. Equip regulatory administrators with audit logs, migration trends, and agency compliance analytics."
             ], badge_text="Governance & Safety", title_color=PRIMARY_EMERALD)

    s4.notes_slide.notes_text_frame.text = (
        "Highlight that our objectives directly map to our functional deliverables: from requirement checking and profile building "
        "to agency verification and regulatory oversight."
    )

    # ==================== SLIDE 5: THE UNIQUE INNOVATION ====================
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "Innovation: How EIECS Differs From Standard Job Portals")

    col_w2 = Inches(5.65)
    add_card(s5, Inches(0.8), Inches(1.8), col_w2, Inches(5.0),
             "Standard Job Boards (LinkedIn, EthioJobs)",
             [
                 "Post generalized job adverts with no country-specific legal validation.",
                 "Job seekers apply blindly without knowing immigration or bilateral treaty requirements.",
                 "No document pre-screening; candidate vetting happens manually by recruiters after application.",
                 "Unlicensed intermediaries can easily pose as recruiters or post fraudulent vacancies.",
                 "No feedback on missing qualifications; unaccepted candidates are simply ignored."
             ], badge_text="Conventional Model", border_color=BORDER_COLOR)

    add_card(s5, Inches(6.85), Inches(1.8), col_w2, Inches(5.0),
             "EIECS Platform Innovation",
             [
                 "Decoupled Rules Engine: Country Requirements + Job Requirements merged dynamically.",
                 "Automated Gap Analysis: Tells applicants Completed, Missing, and Pending documents instantly.",
                 "Readiness Score & Action Plan: Guides users on how and where to acquire missing qualifications (e.g. TVETs).",
                 "Zero Unverified Agencies: Vacancy publishing is strictly locked until Admin verifies official government licenses.",
                 "Built-in Anti-Trafficking Safety: Fee transparency, contract checklists, and direct regulatory escalation."
             ], badge_text="The EIECS Difference", border_color=PRIMARY_EMERALD, card_bg=LIGHT_EMERALD)

    s5.notes_slide.notes_text_frame.text = (
        "This slide is crucial during defense. Advisors always ask: 'Why not just use EthioJobs or Telegram?' "
        "Here we show that EIECS is a legal pre-clearance and safe migration tool, not just an index of vacancies."
    )

    # ==================== SLIDE 6: SCOPE & DELIMITATIONS ====================
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "Project Scope & Boundary Delimitations")

    add_card(s6, Inches(0.8), Inches(1.8), Inches(5.65), Inches(5.0),
             "In Scope (Core Deliverables)",
             [
                 "Three-Tier Portals: Job Seeker, Licensed Agency, System Administrator.",
                 "Intelligent Requirement Engine & Readiness Scoring.",
                 "Document Repository (passport scans, certifications, medical documents).",
                 "Automated Job Matching & Candidate Ranking.",
                 "Application Tracking (Pending -> Review -> Shortlist -> Approved -> Completed).",
                 "In-System Messaging, Dispute & Complaint Redressal Module.",
                 "Regulatory Administrative Dashboard with License Verification Workflow.",
                 "Multilingual UI Support (Amharic, Afaan Oromo, English)."
             ], badge_text="Delivered in Scope", title_color=PRIMARY_EMERALD)

    add_card(s6, Inches(6.85), Inches(1.8), Inches(5.65), Inches(5.0),
             "Out of Scope (Initial Release)",
             [
                 "Direct Payment Processing: To prevent platform financial liability and illegal fee facilitation.",
                 "Direct Embassy / Foreign Visa API: Embassies use closed sovereign portals without open external APIs.",
                 "Biometric Hardware Integration: Biometric data collection is handled exclusively by INVIA / government centers.",
                 "Native Mobile App (iOS/Android): High maintenance overhead; responsive mobile-first web app provided instead.",
                 "Automated Work Visa Issuance: Legal authority remains strictly with destination governments."
             ], badge_text="Delimitations", title_color=TEXT_MUTED)

    s6.notes_slide.notes_text_frame.text = (
        "Advisors appreciate clear scope boundaries. Explain that avoiding direct payment processing in v1 protects the system "
        "from becoming an intermediary for illegal fee exploitation, and explain the technical reasons for embassy API exclusions."
    )

    # ==================== SLIDE 7: USERS & ROLE-BASED ACCESS ====================
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "System Stakeholders & Role Capabilities")

    col_w3 = Inches(3.65)
    gap3 = Inches(0.38)
    top3 = Inches(1.8)
    h3 = Inches(5.0)

    add_card(s7, Inches(0.8), top3, col_w3, h3,
             "Job Seeker",
             [
                 "Target: Ethiopian youth seeking overseas work.",
                 "Build detailed profile & upload credentials.",
                 "Select destination country and target job.",
                 "Run Requirement Checker to inspect readiness.",
                 "Apply for verified agency vacancies.",
                 "Track application lifecycle in real-time.",
                 "Secure chat with agencies & file complaints."
             ], badge_text="End User", title_color=BLUE_ACCENT)

    add_card(s7, Inches(0.8) + col_w3 + gap3, top3, col_w3, h3,
             "Employment Agency",
             [
                 "Target: Officially licensed PEAs.",
                 "Register company and upload operating license.",
                 "Create rich agency public profile.",
                 "Post vacancies with custom requirements.",
                 "Review ranked applicants (match scores).",
                 "Update application milestones.",
                 "Schedule interviews and deliver verified offers."
             ], badge_text="Service Provider", title_color=PRIMARY_EMERALD)

    add_card(s7, Inches(0.8) + (col_w3 + gap3)*2, top3, col_w3, h3,
             "System Admin / MoLS",
             [
                 "Target: Regulators & system controllers.",
                 "Audit and approve/reject agency licenses.",
                 "Maintain country & job requirement rules.",
                 "Investigate escalated complaints.",
                 "Suspend or blacklist non-compliant agencies.",
                 "Monitor national migration analytics.",
                 "Ensure platform data security and privacy."
             ], badge_text="Regulatory Body", title_color=ACCENT_GOLD)

    s7.notes_slide.notes_text_frame.text = (
        "Point out the three distinct roles. Notice how the Administrator represents the Ministry of Labor and Skills or platform governors, "
        "ensuring the system acts as a regulated environment rather than a wild west marketplace."
    )

    # ==================== SLIDE 8: THE REQUIREMENT CHECKER ENGINE ====================
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "Core Engine: Dynamic Requirement Checker & Readiness Scoring")

    # Left box: Matrix Example
    add_card(s8, Inches(0.8), Inches(1.8), Inches(6.0), Inches(5.0),
             "Real-World Matrix: Dubai / Driver",
             [
                 "User selects: Destination = UAE (Dubai), Job = Driver",
                 "• Passport: Completed [Check: Valid > 6 months]",
                 "• Age Requirement: Completed [21 - 40 years]",
                 "• Driving License: Completed [Valid Grade 3 / Auto]",
                 "• Medical Clearance (GAMCA): Pending [Under testing]",
                 "• Language Proficiency (Basic Arabic/English): Missing",
                 "• Employment Contract: Pending [Issued upon selection]",
                 "Overall Readiness Score: 72% Ready",
                 "System generates immediate action plan with TVET links."
             ], badge_text="Execution Example", title_color=BLUE_ACCENT)

    # Right box: Algorithm Logic
    add_card(s8, Inches(7.1), Inches(1.8), Inches(5.4), Inches(5.0),
             "Algorithmic Architecture",
             [
                 "Separation of Concerns: Country rules and Job rules are stored as dynamic database entities (zero code redeployment).",
                 "Hard Blockers vs. Soft Skills:",
                 "  - Hard: Passport, age, medical fitness, legal clearance (Mandatory for application submission).",
                 "  - Soft: Language level, secondary certificates (Improvable through training).",
                 "Readiness Score Formula:",
                 "  Score = (Sum of Completed Weights / Total Weights) * 100",
                 "Cross-Country Comparison: Compare Dubai vs. Qatar vs. Jordan side-by-side."
             ], badge_text="Rule Engine Logic", title_color=PRIMARY_EMERALD)

    s8.notes_slide.notes_text_frame.text = (
        "Demonstrate the requirement checker in detail. This is the centerpiece of the software. Explain how rules live in the database "
        "so when Dubai changes its passport validity rule or Saudi Arabia updates medical mandates, the admin updates the DB without modifying Python code."
    )

    # ==================== SLIDE 9: JOB MATCHING & LIFECYCLE ====================
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "Job Matching & End-to-End Application Lifecycle")

    add_card(s9, Inches(0.8), Inches(1.8), Inches(5.65), Inches(5.0),
             "Weighted Matchmaking Algorithm",
             [
                 "Matches candidate profile against vacancy criteria.",
                 "Weighted scoring parameters:",
                 "  - Required Hard Skills & Licenses: 40% weight",
                 "  - Document & Legal Clearance Status: 30% weight",
                 "  - Relevant Work Experience (Years): 20% weight",
                 "  - Language & Education Match: 10% weight",
                 "Agencies receive applicant feeds ordered by match rank.",
                 "Job seekers only see vacancies they qualify for or are within 80%+ readiness."
             ], badge_text="Candidate Matching", title_color=BLUE_ACCENT)

    add_card(s9, Inches(6.85), Inches(1.8), Inches(5.65), Inches(5.0),
             "Transparent Status Lifecycle",
             [
                 "Every application moves through 6 strictly audited states:",
                 "1. Pending: Application submitted, awaiting initial review.",
                 "2. Under Review: Agency verifying candidate credentials.",
                 "3. Shortlisted: Candidate selected for interview/testing.",
                 "4. Approved: Candidate accepted, contract drafted.",
                 "5. Rejected: Terminated with mandatory feedback reason.",
                 "6. Completed: Visa processed, departure briefing logged.",
                 "Automated SMS/Email notifications at every milestone."
             ], badge_text="Lifecycle Workflow", title_color=PRIMARY_EMERALD)

    s9.notes_slide.notes_text_frame.text = (
        "Explain the application lifecycle. Most job seekers get ghosted on regular sites. EIECS enforces transparency: "
        "status indicators keep applicants informed, and rejection requires a recorded reason to prevent discrimination."
    )

    # ==================== SLIDE 10: JOB SEEKER PROTECTION ====================
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "Job Seeker Protection & Anti-Trafficking Safeguards")

    add_card(s10, Inches(0.8), Inches(1.8), Inches(5.65), Inches(5.0),
             "Pre-Recruitment Protections",
             [
                 "Verified Agency Badge: Displays verified license number, MoLS accreditation, and expiry date.",
                 "Automatic Expired License Lockdown: Agency accounts instantly lose posting rights if license lapses.",
                 "Fee Transparency Declaration: Agencies must state recruitment fee schedule; system flags illegal fees.",
                 "Scam Red-Flag Detector: Warnings against demands for upfront cash, personal passport retention, or informal routes.",
                 "One-Tap 'Report Suspicious Agency' whistleblower button."
             ], badge_text="Vulnerability Shield", title_color=CORAL_RED)

    add_card(s10, Inches(6.85), Inches(1.8), Inches(5.65), Inches(5.0),
             "Contract & Post-Placement Safety",
             [
                 "Standard Contract Verification Checklist: Highlights wage, working hours, accommodation, and safety terms.",
                 "Verified Reviews: Only job seekers who completed an application can rate and review agencies.",
                 "Dispute Redressal Workflow: Formal complaint filing with file evidence; audited by Ministry Admins.",
                 "Suspension & Blacklisting: Offending agencies blacklisted; ongoing applicants automatically alerted.",
                 "Embassy & Hotline Directory: Pre-departure emergency contacts and nearest consular mission data."
             ], badge_text="Contractual Security", title_color=PRIMARY_EMERALD)

    s10.notes_slide.notes_text_frame.text = (
        "This slide highlights the human-centric and social impact dimension. We show examiners that our system isn't just a database "
        "with forms—it is built with safeguards against modern human trafficking, contract fraud, and worker exploitation."
    )

    # ==================== SLIDE 11: SYSTEM ARCHITECTURE ====================
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "System Architecture: Layered MVC & API Pattern")

    col4_w = Inches(2.7)
    gap4 = Inches(0.3)
    top4 = Inches(1.8)
    h4 = Inches(5.0)

    add_card(s11, Inches(0.8), top4, col4_w, h4,
             "Presentation Layer",
             [
                 "Bootstrap 5 UI",
                 "HTML5 / CSS3 / ES6+",
                 "Mobile-first responsive design.",
                 "Low-bandwidth optimization.",
                 "Multilingual components (Amharic, Afaan Oromo, English).",
                 "Dynamic status badges & progress bars."
             ], badge_text="Frontend", title_color=BLUE_ACCENT)

    add_card(s11, Inches(0.8) + (col4_w + gap4), top4, col4_w, h4,
             "Application Layer",
             [
                 "Python / Django Framework",
                 "Django REST Framework (DRF)",
                 "Requirement Checker Engine",
                 "Matchmaking Algorithm",
                 "Role-Based Access Control (RBAC)",
                 "File validation & scanning pipelines."
             ], badge_text="Core Logic", title_color=PRIMARY_EMERALD)

    add_card(s11, Inches(0.8) + (col4_w + gap4)*2, top4, col4_w, h4,
             "Async / Task Queue",
             [
                 "Celery Task Worker",
                 "Redis In-Memory Broker",
                 "Automated license expiry sweeps.",
                 "Asynchronous email & SMS dispatch.",
                 "Document expiry reminders.",
                 "Notification fan-outs."
             ], badge_text="Background", title_color=ACCENT_GOLD)

    add_card(s11, Inches(0.8) + (col4_w + gap4)*3, top4, col4_w, h4,
             "Data & Storage Layer",
             [
                 "MySQL 8.0 Relational DB",
                 "ACID Compliance & Foreign Keys",
                 "Django ORM Abstraction",
                 "Private Document Storage",
                 "AES-256 encrypted passport & medical files.",
                 "Signed time-limited URLs."
             ], badge_text="Data Store", title_color=DARK_NAVY)

    s11.notes_slide.notes_text_frame.text = (
        "Walk through the architectural tiers: Presentation (Bootstrap/HTML5 for lightweight mobile access), "
        "Application (Django & DRF for business logic and the Requirement Engine), Task Queue (Celery/Redis for background jobs), "
        "and Data (MySQL + encrypted file storage)."
    )

    # ==================== SLIDE 12: DATABASE DESIGN ====================
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, "Database Design: Core Entities & Relationships")

    add_card(s12, Inches(0.8), Inches(1.8), Inches(5.65), Inches(5.0),
             "Primary Relational Schema",
             [
                 "Users: Core auth table (email, phone, hashed password, role, is_active).",
                 "JobSeekers: 1-to-1 with User (age, gender, education, passport_no, country_pref).",
                 "Agencies: 1-to-1 with User (company_name, license_no, status, address).",
                 "AgencyLicenses: Foreign key to Agency (license_doc, expiry_date, verified_by).",
                 "Countries & JobCategories: Master destination and occupational catalogs.",
                 "Jobs: Belongs to Agency, Country, and JobCategory (vacancies, salary, deadline).",
                 "Applications: Connects JobSeeker to Job (status, match_score, created_at)."
             ], badge_text="Primary Tables", title_color=BLUE_ACCENT)

    add_card(s12, Inches(6.85), Inches(1.8), Inches(5.65), Inches(5.0),
             "Requirement & Governance Tables",
             [
                 "CountryRequirements: (country_id, req_name, is_mandatory, rule_type).",
                 "JobRequirements: (job_category_id, skill_name, cert_required, weight).",
                 "ApplicantDocuments: (job_seeker_id, doc_type, file_path, expiry, verified).",
                 "RequirementStatus: Audit of requirement evaluations per application.",
                 "Messages: Application-scoped chat between JobSeeker and Agency.",
                 "Complaints: (complainant_id, agency_id, category, evidence, resolution).",
                 "AuditLogs: Tamper-evident trail of administrative status transitions."
             ], badge_text="Compliance Schema", title_color=PRIMARY_EMERALD)

    s12.notes_slide.notes_text_frame.text = (
        "Explain how the schema supports dynamic requirements. CountryRequirements and JobRequirements are relational tables, "
        "not hardcoded columns. This allows unlimited requirements without schema migrations."
    )

    # ==================== SLIDE 13: END-TO-END SYSTEM FLOW ====================
    s13 = prs.slides.add_slide(blank_layout)
    add_header(s13, "System Flow: The 12-Step Safe Migration Journey")

    add_card(s13, Inches(0.8), Inches(1.8), Inches(5.65), Inches(5.0),
             "Phase A: Preparation & Pre-Screening",
             [
                 "Step 1: Job seeker registers and verifies phone/email.",
                 "Step 2: Completes personal profile and uploads credentials.",
                 "Step 3: Selects target destination country (e.g. UAE).",
                 "Step 4: Selects occupational category (e.g. Electrician).",
                 "Step 5: Requirement Checker compares profile vs. rules.",
                 "Step 6: System generates Readiness Score & Action Plan.",
                 "Step 7: If requirements unmet, guides user to TVET centers."
             ], badge_text="Candidate Preparation", title_color=BLUE_ACCENT)

    add_card(s13, Inches(6.85), Inches(1.8), Inches(5.65), Inches(5.0),
             "Phase B: Application & Recruitment",
             [
                 "Step 8: Verified matches displayed from licensed agencies.",
                 "Step 9: Job seeker submits application with verified dossier.",
                 "Step 10: Agency reviews candidate dossier (match ranked).",
                 "Step 11: In-system communication and interview scheduling.",
                 "Step 12: Recruiter approves offer, uploads verified contract; applicant tracks visa and pre-departure orientation."
             ], badge_text="Agency Recruitment", title_color=PRIMARY_EMERALD)

    s13.notes_slide.notes_text_frame.text = (
        "Walk the panel step-by-step through the user experience. Emphasize that the user cannot apply to vacancies until "
        "their readiness meets legal thresholds, saving everyone time and protecting the applicant."
    )

    # ==================== SLIDE 14: NON-FUNCTIONAL REQUIREMENTS ====================
    s14 = prs.slides.add_slide(blank_layout)
    add_header(s14, "Non-Functional Requirements & Security Protocols")

    col_w5 = Inches(5.65)
    add_card(s14, Inches(0.8), Inches(1.8), col_w5, Inches(5.0),
             "Security & Data Privacy (Rigorous Protection)",
             [
                 "Encrypted Storage: Passport scans, national IDs, and medical files encrypted at rest (AES-256).",
                 "Time-Limited Signed URLs: Direct file paths never exposed; accessed via temporary authorization tokens.",
                 "Role-Based Access Control (RBAC): Strict segregation between Job Seeker, Agency, and Admin views.",
                 "Two-Factor Authentication (OTP): Mandatory 2FA for Agency and Regulatory Admin accounts.",
                 "Rate Limiting & Anti-Brute Force: Login throttle and bot defense on registration endpoints."
             ], badge_text="Security", title_color=CORAL_RED)

    add_card(s14, Inches(6.85), Inches(1.8), col_w5, Inches(5.0),
             "Performance, Accessibility & Reliability",
             [
                 "Low-Bandwidth Mobile Optimization: Sub-2-second page loads over 3G/EDGE mobile networks.",
                 "Accessibility & Low-Literacy Support: Icon-guided UI, assisted registration mode for kebele offices.",
                 "Multilingual Localization: Full interface translation (Amharic, Afaan Oromo, English).",
                 "High Availability & Backups: Automated daily database snapshots and offsite redundancy.",
                 "Maintainability: Modular Django apps with isolated requirement logic for continuous unit testing."
             ], badge_text="Accessibility & Scale", title_color=PRIMARY_EMERALD)

    s14.notes_slide.notes_text_frame.text = (
        "Highlight security and privacy. In overseas employment, passports and medical reports are extremely sensitive. "
        "We discuss AES-256 encryption, signed URLs, and multilingual accessibility for users in regional towns."
    )

    # ==================== SLIDE 15: IMPLEMENTATION PHASES ====================
    s15 = prs.slides.add_slide(blank_layout)
    add_header(s15, "Development Roadmap & Phased Implementation")

    col_w6 = Inches(2.7)
    gap6 = Inches(0.3)
    top6 = Inches(1.8)
    h6 = Inches(5.0)

    add_card(s15, Inches(0.8), top6, col_w6, h6,
             "Phase 1: MVP Core",
             [
                 "Month 1 - 2",
                 "• User & Agency Auth",
                 "• Profile builder",
                 "• Document uploads",
                 "• Country & Job catalogs",
                 "• Requirement Checker",
                 "• Basic job application",
                 "• Status tracking."
             ], badge_text="Milestone 1", title_color=BLUE_ACCENT)

    add_card(s15, Inches(0.8) + (col_w6 + gap6), top6, col_w6, h6,
             "Phase 2: Governance",
             [
                 "Month 3",
                 "• Agency license vetting",
                 "• In-system messaging",
                 "• Complaint management",
                 "• Notification engine",
                 "• Admin review console",
                 "• Rejection feedback loop."
             ], badge_text="Milestone 2", title_color=PRIMARY_EMERALD)

    add_card(s15, Inches(0.8) + (col_w6 + gap6)*2, top6, col_w6, h6,
             "Phase 3: Enhancement",
             [
                 "Month 4",
                 "• Readiness score engine",
                 "• TVET training links",
                 "• Verified review system",
                 "• Macro analytics dashboard",
                 "• Multilingual UI (Amharic, Afaan Oromo)."
             ], badge_text="Milestone 3", title_color=ACCENT_GOLD)

    add_card(s15, Inches(0.8) + (col_w6 + gap6)*3, top6, col_w6, h6,
             "Phase 4: Expansion",
             [
                 "Future Horizon",
                 "• USSD / SMS offline mode",
                 "• Direct MoLS API sync",
                 "• Progressive Web App (PWA)",
                 "• Consular integration",
                 "• Pre-departure e-learning."
             ], badge_text="Milestone 4", title_color=DARK_NAVY)

    s15.notes_slide.notes_text_frame.text = (
        "Demonstrates sound software engineering methodology: an iterative Agile roadmap starting with a tight MVP "
        "and advancing systematically into governance, analytics, and national expansion."
    )

    # ==================== SLIDE 16: RISKS & MITIGATION ====================
    s16 = prs.slides.add_slide(blank_layout)
    add_header(s16, "Risk Analysis & Mitigation Strategies")

    add_card(s16, Inches(0.8), Inches(1.8), Inches(5.65), Inches(5.0),
             "Identified Operational Risks",
             [
                 "Risk 1: Fraudulent or expired agency licenses uploaded to bypass vetting.",
                 "Risk 2: Outdated foreign country requirements leading to rejected visas.",
                 "Risk 3: Leakage of personal documents (passports, IDs, medical results).",
                 "Risk 4: Low digital literacy and internet connectivity in rural zones.",
                 "Risk 5: Retaliatory or fabricated agency reviews by rejected applicants."
             ], badge_text="Risk Assessment", title_color=CORAL_RED)

    add_card(s16, Inches(6.85), Inches(1.8), Inches(5.65), Inches(5.0),
             "Engineering & Procedural Mitigations",
             [
                 "Mitigation 1: Multi-stage Admin audit workflow with automated expiry sweeps and MoLS validation.",
                 "Mitigation 2: Requirement rule versioning with scheduled regulatory review reminders.",
                 "Mitigation 3: Encrypted private cloud storage, signed URLs, and tamper-evident audit logs.",
                 "Mitigation 4: Mobile-first low-data UI, icon guidance, and assisted Kebele operator mode.",
                 "Mitigation 5: Review privileges restricted strictly to candidates who completed full placement."
             ], badge_text="Mitigation Strategy", title_color=PRIMARY_EMERALD)

    s16.notes_slide.notes_text_frame.text = (
        "Panelists frequently test whether candidates anticipate real-world risks. Point out our proactive mitigations for data leaks, "
        "fake licenses, and digital literacy barriers."
    )

    # ==================== SLIDE 17: EXPECTED IMPACT & CONCLUSION ====================
    s17 = prs.slides.add_slide(blank_layout)
    add_header(s17, "Expected Impact & Conclusion")

    add_card(s17, Inches(0.8), Inches(1.8), Inches(5.65), Inches(5.0),
             "Anticipated Socio-Economic Impact",
             [
                 "Curtailing Illegal Migration: Direct transparency dismantles the monopoly of predatory illegal brokers ('delalas').",
                 "Protection of Migrant Rights: Pre-departure contract verification prevents unexpected wage deductions and passport confiscation.",
                 "Streamlined Agency Operations: Pre-screened candidate dossiers reduce recruitment cycle time by over 50%.",
                 "Data-Driven Policy Making: Gives the Ministry of Labor and Skills real-time data on labor export demand and regional skill gaps."
             ], badge_text="National Impact", title_color=PRIMARY_EMERALD)

    add_card(s17, Inches(6.85), Inches(1.8), Inches(5.65), Inches(5.0),
             "Concluding Remarks",
             [
                 "EIECS is not merely a job board; it is an intelligent, regulatory-compliant safe migration ecosystem.",
                 "It guarantees that every Ethiopian citizen knows their legal requirements, addresses their missing skills, and connects with legitimate agencies before leaving home.",
                 "The system is technically feasible, socially urgent, and economically transformative.",
                 "Thank you for your time and guidance. We welcome your questions and suggestions."
             ], badge_text="Final Takeaway", title_color=DARK_NAVY)

    s17.notes_slide.notes_text_frame.text = (
        "Reiterate the core takeaway: EIECS empowers Ethiopian citizens with knowledge, protects them from exploitation, "
        "and equips agencies with qualified talent. Conclude confidently and invite examiner questions."
    )

    # ==================== SLIDE 18: Q&A SLIDE ====================
    s18 = prs.slides.add_slide(blank_layout)
    bg18 = s18.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg18.fill.solid()
    bg18.fill.fore_color.rgb = DARK_NAVY
    bg18.line.fill.background()

    qa_box = s18.shapes.add_textbox(Inches(1.5), Inches(2.0), Inches(10.333), Inches(3.5))
    tf18 = qa_box.text_frame
    tf18.word_wrap = True

    p = tf18.paragraphs[0]
    p.text = "QUESTIONS & ANSWERS"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = PRIMARY_EMERALD

    p = tf18.add_paragraph()
    p.text = "Thank You For Your Attention"
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.space_before = Pt(10)
    p.space_after = Pt(20)

    p = tf18.add_paragraph()
    p.text = "Ethiopian International Employment Connection System (EIECS)\nProject Proposal & System Specification Defense"
    p.font.size = Pt(16)
    p.font.color.rgb = RGBColor(203, 213, 225)

    s18.notes_slide.notes_text_frame.text = (
        "Stand ready for questions regarding architecture, the Requirement Checker algorithm, database normalization, and security."
    )

    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EIECS_Presentation.pptx")
    prs.save(output_path)
    print(f"Successfully generated PowerPoint deck at: {output_path}")

if __name__ == "__main__":
    create_deck()
