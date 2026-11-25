import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent / 'backend'
sys.path.insert(0, str(backend_dir))

import django
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eiecs_core.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import JobSeekerProfile, AgencyProfile
from catalog.models import Country, JobCategory, CountryRequirement, JobRequirement, TrainingCenter
from recruitment.models import ApplicantDocument, JobVacancy, Application, Complaint

User = get_user_model()

def run_seed():
    print("Clearing old test data...")
    User.objects.filter(is_superuser=False).delete()
    Country.objects.all().delete()
    JobCategory.objects.all().delete()
    TrainingCenter.objects.all().delete()

    print("Creating System Administrators and Users...")
    admin_user, _ = User.objects.get_or_create(
        username='mols_admin',
        defaults={
            'email': 'admin@mols.gov.et',
            'role': 'ADMIN',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    admin_user.set_password('Admin@1234')
    admin_user.save()

    # ==================== 1. COUNTRIES ====================
    print("Seeding Countries...")
    countries_data = [
        {
            'name': 'UAE (Dubai / Abu Dhabi)',
            'code': 'UAE',
            'flag_emoji': '🇦🇪',
            'min_age': 21,
            'max_age': 40,
            'embassy_contact': 'Embassy of Ethiopia in Abu Dhabi: +971-2-6655111 / Dubai Consulate: +971-4-2699111',
            'overview': 'Key destination for drivers, hospitality staff, construction technicians, and facilities management.'
        },
        {
            'name': 'Saudi Arabia (Riyadh / Jeddah)',
            'code': 'KSA',
            'flag_emoji': '🇸🇦',
            'min_age': 21,
            'max_age': 45,
            'embassy_contact': 'Embassy of Ethiopia in Riyadh: +966-11-4823434 / Jeddah Consulate: +966-12-6651234',
            'overview': 'Large bilateral labor corridor for skilled technicians, drivers, domestic support, and healthcare.'
        },
        {
            'name': 'Qatar (Doha)',
            'code': 'QAT',
            'flag_emoji': '🇶🇦',
            'min_age': 21,
            'max_age': 42,
            'embassy_contact': 'Embassy of Ethiopia in Doha: +974-4483-3333',
            'overview': 'High demand for security personnel, logistics, electricians, and hospitality specialists.'
        },
        {
            'name': 'Kuwait',
            'code': 'KWT',
            'flag_emoji': '🇰🇼',
            'min_age': 21,
            'max_age': 40,
            'embassy_contact': 'Embassy of Ethiopia in Kuwait City: +965-2533-3333',
            'overview': 'Bilateral labor agreements for hospitality, technical maintenance, and transport.'
        },
        {
            'name': 'Jordan (Amman)',
            'code': 'JOR',
            'flag_emoji': '🇯🇴',
            'min_age': 20,
            'max_age': 40,
            'embassy_contact': 'Embassy of Ethiopia in Amman: +962-6-592-2222',
            'overview': 'Garment industry, textile manufacturing, and domestic support specialists.'
        },
        {
            'name': 'Germany',
            'code': 'DEU',
            'flag_emoji': '🇩🇪',
            'min_age': 20,
            'max_age': 45,
            'embassy_contact': 'Embassy of Ethiopia in Berlin: +49-30-772060',
            'overview': 'Skilled migration opportunities under the Opportunity Card for certified nurses and IT professionals.'
        },
        {
            'name': 'Canada',
            'code': 'CAN',
            'flag_emoji': '🇨🇦',
            'min_age': 21,
            'max_age': 45,
            'embassy_contact': 'Embassy of Ethiopia in Ottawa: +1-613-233-8788',
            'overview': 'Federal skilled trades, agricultural support, and specialized caregiver pathways.'
        },
    ]

    country_map = {}
    for cd in countries_data:
        c, _ = Country.objects.get_or_create(code=cd['code'], defaults=cd)
        country_map[c.code] = c

    # ==================== 2. JOB CATEGORIES ====================
    print("Seeding Job Categories...")
    categories_data = [
        {'title': 'Commercial Driver', 'icon': 'bi-truck', 'min_education': 'Secondary School', 'description': 'Heavy vehicle, light truck, bus, and taxi driving operations.'},
        {'title': 'Certified Nurse / Healthcare Worker', 'icon': 'bi-heart-pulse', 'min_education': 'Diploma / Degree', 'description': 'Clinical nursing, patient care, and eldercare assistance.'},
        {'title': 'Cook / Culinary Chef', 'icon': 'bi-egg-fried', 'min_education': 'TVET Level II', 'description': 'Hotel kitchen, catering, and restaurant meal preparation.'},
        {'title': 'Electrician / Maintenance Tech', 'icon': 'bi-lightning-charge', 'min_education': 'TVET Level III', 'description': 'Residential and industrial electrical installation and repair.'},
        {'title': 'IT Support & Systems Tech', 'icon': 'bi-laptop', 'min_education': 'BSc / Diploma', 'description': 'Hardware maintenance, network setup, and technical troubleshooting.'},
        {'title': 'Waiter / Food & Beverage Server', 'icon': 'bi-cup-hot', 'min_education': 'Secondary School', 'description': 'Hotel, restaurant, and cafe hospitality service.'},
        {'title': 'Housekeeper & Facility Caretaker', 'icon': 'bi-house-heart', 'min_education': 'Primary / Secondary', 'description': 'Domestic residence upkeep, laundry, and family support.'},
        {'title': 'Construction Worker / Mason', 'icon': 'bi-tools', 'min_education': 'Primary / TVET', 'description': 'Structural masonry, carpentry, and site construction operations.'},
        {'title': 'Industrial Cleaner', 'icon': 'bi-stars', 'min_education': 'Primary School', 'description': 'Commercial building, airport, and mall sanitation.'},
    ]

    cat_map = {}
    for catd in categories_data:
        cat, _ = JobCategory.objects.get_or_create(title=catd['title'], defaults=catd)
        cat_map[cat.title] = cat

    # ==================== 3. COUNTRY REQUIREMENTS ====================
    print("Seeding Country Requirements...")
    gulf_countries = [country_map['UAE'], country_map['KSA'], country_map['QAT'], country_map['KWT'], country_map['JOR']]
    for c in gulf_countries:
        CountryRequirement.objects.create(
            country=c,
            name='Valid Biometric Passport (> 6 months)',
            rule_type='PASSPORT',
            description='Machine-readable biometric passport with at least 6 months validity from expected departure date.',
            is_mandatory=True,
            weight=1.0,
            action_guidance='Renew or obtain at Immigration and Citizenship Service (ICS) head office or regional branch.'
        )
        CountryRequirement.objects.create(
            country=c,
            name='Age Eligibility (21 - 40 Years)',
            rule_type='AGE',
            description='Must satisfy bilateral labor treaty minimum age limit.',
            is_mandatory=True,
            weight=1.0,
            action_guidance='Verify national digital ID or birth certificate date of birth.'
        )
        CountryRequirement.objects.create(
            country=c,
            name='GAMCA Medical Fitness Clearance',
            rule_type='MEDICAL',
            description='Mandatory health screening covering infectious diseases, chest X-ray, and blood panel.',
            is_mandatory=True,
            weight=1.0,
            action_guidance='Undergo clinical screening at GAMCA-accredited clinic in Addis Ababa.'
        )
        CountryRequirement.objects.create(
            country=c,
            name='Federal Police Criminal Clearance',
            rule_type='POLICE',
            description='Fingerprint criminal background check proving no active felony conviction.',
            is_mandatory=True,
            weight=0.8,
            action_guidance='Obtain certificate from Ethiopian Federal Police Commission Forensic Department.'
        )
        CountryRequirement.objects.create(
            country=c,
            name='Basic Language Orientation (Arabic / English)',
            rule_type='LANGUAGE',
            description='Ability to comprehend basic workplace safety commands and daily conversation.',
            is_mandatory=False,
            weight=0.5,
            action_guidance='Attend free language orientation modules at local TVET centers.'
        )
        CountryRequirement.objects.create(
            country=c,
            name='Standard Bilateral Employment Contract',
            rule_type='CONTRACT',
            description='Government-approved standard employment contract uploaded and registered with MoLS.',
            is_mandatory=True,
            weight=1.0,
            action_guidance='Contract provided upon selection by verified agency; ensure wage and housing clauses match.'
        )

    # Western countries
    for c in [country_map['DEU'], country_map['CAN']]:
        CountryRequirement.objects.create(
            country=c,
            name='Valid International Passport (> 12 months)',
            rule_type='PASSPORT',
            description='Biometric international passport with at least 1 year validity.',
            is_mandatory=True,
            weight=1.0,
            action_guidance='Renew passport via Ethiopian ICS.'
        )
        CountryRequirement.objects.create(
            country=c,
            name='Police Clearance Certificate',
            rule_type='POLICE',
            description='Authenticated criminal background check attested by Ministry of Foreign Affairs (MFA).',
            is_mandatory=True,
            weight=1.0,
            action_guidance='Authenticate clearance at MFA Directorate of Consular Affairs.'
        )
        CountryRequirement.objects.create(
            country=c,
            name='Language Proficiency (B1 German or IELTS 6.0 English)',
            rule_type='LANGUAGE',
            description='Recognized language certificate (Goethe-Zertifikat / IELTS).',
            is_mandatory=True,
            weight=1.0,
            action_guidance='Register for exam at Goethe-Institut Addis Ababa or British Council.'
        )

    # ==================== 4. JOB REQUIREMENTS ====================
    print("Seeding Job Requirements...")
    JobRequirement.objects.create(
        job_category=cat_map['Commercial Driver'],
        skill_name='Valid Grade 3 / Auto Commercial Driving License',
        description='Official Ethiopian driver license with minimum 2 years driving record.',
        is_mandatory=True,
        weight=1.0,
        action_guidance='Verify or upgrade license at Transport and Logistics Authority.'
    )
    JobRequirement.objects.create(
        job_category=cat_map['Commercial Driver'],
        skill_name='Minimum 2 Years Commercial Driving Experience',
        description='Documented experience driving passenger buses or freight delivery vehicles.',
        is_mandatory=False,
        weight=0.6,
        action_guidance='Obtain letter of service from previous transport employer.'
    )

    JobRequirement.objects.create(
        job_category=cat_map['Certified Nurse / Healthcare Worker'],
        skill_name='Nursing Board Diploma / BSc & Professional License',
        description='Accredited nursing qualification recognized by Ministry of Health.',
        is_mandatory=True,
        weight=1.0,
        action_guidance='Complete licensing examination at Ethiopian Health Professionals Council.'
    )
    JobRequirement.objects.create(
        job_category=cat_map['Certified Nurse / Healthcare Worker'],
        skill_name='TVET COC Level IV Healthcare Certificate',
        description='Center of Competence assessment clearance.',
        is_mandatory=True,
        weight=0.8,
        action_guidance='Take COC evaluation at regional assessment agency.'
    )

    JobRequirement.objects.create(
        job_category=cat_map['Electrician / Maintenance Tech'],
        skill_name='TVET Level III-IV Electrical Technology Certificate',
        description='Formal vocational diploma covering residential wiring, schematic diagrams, and safety.',
        is_mandatory=True,
        weight=1.0,
        action_guidance='Obtain certified diploma from public or accredited private TVET college.'
    )
    JobRequirement.objects.create(
        job_category=cat_map['Electrician / Maintenance Tech'],
        skill_name='Occupational COC Competence Clearance',
        description='Official COC certificate in Electrical Installation.',
        is_mandatory=True,
        weight=0.8,
        action_guidance='Schedule COC test at regional TVET bureau.'
    )

    JobRequirement.objects.create(
        job_category=cat_map['Cook / Culinary Chef'],
        skill_name='TVET Level II Food Preparation Certificate',
        description='Culinary arts training and hygienic food handling.',
        is_mandatory=True,
        weight=0.8,
        action_guidance='Enroll at Catering and Tourism Training Institute (CTTI).'
    )

    # ==================== 5. TVET COLLEGES ====================
    print("Seeding Accredited TVET Centers...")
    tvet_data = [
        {
            'name': 'Tegbare-Id Polytechnic College',
            'city_subcity': 'Lideta Sub-City, Addis Ababa',
            'phone': '+251-11-5511388',
            'courses_offered': 'Electrical Installation (Level I-IV), Automotive Driving & Maintenance, Heavy Machinery, Welding',
            'estimated_duration_weeks': 6,
            'estimated_cost_etb': 'Free / MoLS Subsidized',
        },
        {
            'name': 'General Wingate Polytechnic College',
            'city_subcity': 'Gulele Sub-City, Addis Ababa',
            'phone': '+251-11-2754321',
            'courses_offered': 'Commercial Vehicle Driving (Grade 3), Construction Masonry, Facility Maintenance, Electronics',
            'estimated_duration_weeks': 4,
            'estimated_cost_etb': 'Government Sponsored',
        },
        {
            'name': 'Catering and Tourism Training Institute (CTTI)',
            'city_subcity': 'Kirkos Sub-City, Mexico Area, Addis Ababa',
            'phone': '+251-11-5517900',
            'courses_offered': 'Professional Cooking, Food & Beverage Service (Waiter), Housekeeping & Hospitality Management',
            'estimated_duration_weeks': 8,
            'estimated_cost_etb': '2,500 ETB (Subsidized)',
        },
        {
            'name': 'Misrak Polytechnic College',
            'city_subcity': 'Yeka Sub-City, Addis Ababa',
            'phone': '+251-11-6461234',
            'courses_offered': 'IT Systems Support, Healthcare Assistance & Eldercare, Basic Arabic & English Communication',
            'estimated_duration_weeks': 4,
            'estimated_cost_etb': 'Free / MoLS Sponsored',
        },
        {
            'name': 'Entoto TVET College',
            'city_subcity': 'Arada Sub-City, Addis Ababa',
            'phone': '+251-11-1234567',
            'courses_offered': 'Plumbing, Domestic Electrical Wiring, Garment & Textile Manufacturing',
            'estimated_duration_weeks': 6,
            'estimated_cost_etb': 'Free',
        },
    ]
    for td in tvet_data:
        TrainingCenter.objects.create(**td)

    # ==================== 6. AGENCIES ====================
    print("Seeding Licensed Agencies...")
    agencies_info = [
        {
            'username': 'alnajah_recruitment',
            'name': 'Al-Najah Overseas Employment Agency PLC',
            'license': 'MOLS/PEA/2024/0082',
            'status': 'VERIFIED',
            'phone': '+251-11-6638890',
            'address': 'Bole Medhanealem, Snap Plaza 4th Floor, Addis Ababa',
            'fee': 'Zero fee charged to job seekers. All expenses borne by foreign employer.',
        },
        {
            'username': 'ethiogulf_hr',
            'name': 'Ethio-Gulf Human Capital Solutions',
            'license': 'MOLS/PEA/2023/0045',
            'status': 'VERIFIED',
            'phone': '+251-11-5541200',
            'address': 'Kazanchis, Joseph Tito Street, Addis Ababa',
            'fee': 'Fully employer-sponsored. Includes roundtrip airfare, visa, and insurance.',
        },
        {
            'username': 'redsea_global',
            'name': 'Red Sea International Labor Connection',
            'license': 'MOLS/PEA/2024/0119',
            'status': 'VERIFIED',
            'phone': '+251-11-6670011',
            'address': 'Gerji, Imperial Hotel Area, Addis Ababa',
            'fee': 'Bilateral government-standard terms with zero upfront candidate charges.',
        },
        {
            'username': 'sunrise_agency',
            'name': 'Sunrise Overseas Labor Link',
            'license': 'MOLS/PEA/2026/0201',
            'status': 'PENDING',
            'phone': '+251-91-1223344',
            'address': 'Piassa, Churchill Road, Addis Ababa',
            'fee': 'Pending regulatory inspection of declared fee schedule.',
        },
    ]

    agency_profiles = []
    for ag in agencies_info:
        u, _ = User.objects.get_or_create(
            username=ag['username'],
            defaults={'email': f"{ag['username']}@pea.et", 'role': 'AGENCY'}
        )
        u.set_password('Agency@1234')
        u.save()

        p, _ = AgencyProfile.objects.get_or_create(
            user=u,
            defaults={
                'agency_name': ag['name'],
                'license_number': ag['license'],
                'verification_status': ag['status'],
                'office_address': ag['address'],
                'contact_phone': ag['phone'],
                'contact_email': f"info@{ag['username']}.com",
                'declared_fee_schedule': ag['fee'],
                'is_active_recruiter': (ag['status'] == 'VERIFIED'),
                'license_expiry_date': date.today() + timedelta(days=365),
                'verified_by': admin_user if ag['status'] == 'VERIFIED' else None,
            }
        )
        agency_profiles.append(p)

    # ==================== 7. JOB VACANCIES ====================
    print("Seeding Verified Job Vacancies...")
    v1 = JobVacancy.objects.create(
        agency=agency_profiles[0],
        country=country_map['UAE'],
        category=cat_map['Commercial Driver'],
        title='Dubai Taxi & Airport Shuttle Driver (50 Openings)',
        open_positions=50,
        salary_monthly='2,200 - 3,500 AED / Month + Commission',
        contract_years=2,
        accommodation_provided=True,
        food_provided_or_allowance=True,
        passport_retention_prohibited=True,
        job_description='Driving passenger vehicles across Dubai metropolitan area and DXB Airport transfers. Clean driving record required.'
    )

    v2 = JobVacancy.objects.create(
        agency=agency_profiles[1],
        country=country_map['KSA'],
        category=cat_map['Certified Nurse / Healthcare Worker'],
        title='Staff Nurse - Ministry of Health Hospital Riyadh',
        open_positions=30,
        salary_monthly='4,500 - 6,000 SAR / Month',
        contract_years=2,
        accommodation_provided=True,
        food_provided_or_allowance=True,
        passport_retention_prohibited=True,
        job_description='Hospital general ward nursing, ICU, and maternal healthcare departments. Furnished accommodation and flight tickets provided.'
    )

    v3 = JobVacancy.objects.create(
        agency=agency_profiles[2],
        country=country_map['QAT'],
        category=cat_map['Electrician / Maintenance Tech'],
        title='Industrial Facility Electrician - Doha Facilities Corp',
        open_positions=25,
        salary_monthly='2,500 - 3,200 QAR / Month',
        contract_years=2,
        accommodation_provided=True,
        food_provided_or_allowance=True,
        passport_retention_prohibited=True,
        job_description='Electrical repairs, panel installation, wiring maintenance for commercial complexes.'
    )

    v4 = JobVacancy.objects.create(
        agency=agency_profiles[0],
        country=country_map['UAE'],
        category=cat_map['Cook / Culinary Chef'],
        title='Hotel Line Cook & Banquet Assistant (Dubai Marina)',
        open_positions=15,
        salary_monthly='2,000 - 2,800 AED / Month',
        contract_years=2,
        accommodation_provided=True,
        food_provided_or_allowance=True,
        passport_retention_prohibited=True,
        job_description='Food preparation and kitchen line operations for 4-star international hotel chain.'
    )

    # ==================== 8. JOB SEEKERS ====================
    print("Seeding Sample Job Seekers with Varying Profiles...")
    
    # Candidate 1: Ready Candidate (Bekele Tadesse - Driver)
    u1, _ = User.objects.get_or_create(username='bekele_tadesse', defaults={'email': 'bekele@gmail.com', 'role': 'JOB_SEEKER'})
    u1.set_password('User@1234')
    u1.save()
    p1 = JobSeekerProfile.objects.create(
        user=u1,
        full_name='Bekele Tadesse Gudeta',
        age=28,
        gender='MALE',
        address='Bole Sub-City, Addis Ababa',
        phone_number='+251-91-1456789',
        education_level='SECONDARY',
        years_experience=4,
        skills='Commercial driving, GPS navigation, defensive driving',
        languages='Amharic, Basic English, Basic Arabic',
        passport_status='VALID',
        passport_number='EP1234567',
        preferred_country=country_map['UAE'],
        preferred_job_category=cat_map['Commercial Driver'],
    )
    ApplicantDocument.objects.create(
        job_seeker=p1,
        doc_type='PASSPORT',
        document_name='Biometric Passport EP1234567.pdf',
        status='VERIFIED',
    )
    ApplicantDocument.objects.create(
        job_seeker=p1,
        doc_type='DRIVING_LICENSE',
        document_name='Grade 3 Driving License.pdf',
        status='VERIFIED',
    )
    ApplicantDocument.objects.create(
        job_seeker=p1,
        doc_type='MEDICAL_GAMCA',
        document_name='GAMCA Fit Certificate.pdf',
        status='VERIFIED',
    )
    ApplicantDocument.objects.create(
        job_seeker=p1,
        doc_type='POLICE_CLEARANCE',
        document_name='Federal Police Fingerprint Clearance.pdf',
        status='VERIFIED',
    )

    # Candidate 2: Nurse Candidate (Tigist Haile)
    u2, _ = User.objects.get_or_create(username='tigist_haile', defaults={'email': 'tigist@gmail.com', 'role': 'JOB_SEEKER'})
    u2.set_password('User@1234')
    u2.save()
    p2 = JobSeekerProfile.objects.create(
        user=u2,
        full_name='Tigist Hailemariam Mengistu',
        age=26,
        gender='FEMALE',
        address='Kirkos Sub-City, Addis Ababa',
        phone_number='+251-92-3344556',
        education_level='DIPLOMA',
        years_experience=3,
        skills='Clinical nursing, pediatric care, triage, emergency response',
        languages='Amharic, Fluent English',
        passport_status='VALID',
        passport_number='EP9876543',
        preferred_country=country_map['KSA'],
        preferred_job_category=cat_map['Certified Nurse / Healthcare Worker'],
    )
    ApplicantDocument.objects.create(
        job_seeker=p2,
        doc_type='PASSPORT',
        document_name='Biometric Passport EP9876543.pdf',
        status='VERIFIED',
    )
    ApplicantDocument.objects.create(
        job_seeker=p2,
        doc_type='TVET_COC',
        document_name='Nursing Board COC Level IV.pdf',
        status='VERIFIED',
    )
    ApplicantDocument.objects.create(
        job_seeker=p2,
        doc_type='MEDICAL_GAMCA',
        document_name='GAMCA Screening Lab.pdf',
        status='PENDING_AUDIT',
    )

    # Candidate 3: Young Electrician Candidate (Mohammed Kedir)
    u3, _ = User.objects.get_or_create(username='mohammed_kedir', defaults={'email': 'mohammed@gmail.com', 'role': 'JOB_SEEKER'})
    u3.set_password('User@1234')
    u3.save()
    p3 = JobSeekerProfile.objects.create(
        user=u3,
        full_name='Mohammed Kedir Ali',
        age=23,
        gender='MALE',
        address='Nifas Silk Sub-City, Addis Ababa',
        phone_number='+251-93-5566778',
        education_level='TVET_CERTIFICATE',
        years_experience=2,
        skills='Electrical circuitry, conduit piping, residential wiring',
        languages='Amharic, Basic Arabic',
        passport_status='EXPIRING_SOON',
        passport_number='EP5544332',
        preferred_country=country_map['QAT'],
        preferred_job_category=cat_map['Electrician / Maintenance Tech'],
    )
    ApplicantDocument.objects.create(
        job_seeker=p3,
        doc_type='TVET_COC',
        document_name='Electrical Installation COC Level III.pdf',
        status='VERIFIED',
    )

    # ==================== 9. APPLICATIONS & COMPLAINTS ====================
    print("Seeding Sample Applications and Complaints...")
    Application.objects.create(
        job_seeker=p1,
        job=v1,
        status='SHORTLISTED',
        match_score=94.5,
        readiness_at_submission=98.0,
    )

    Application.objects.create(
        job_seeker=p2,
        job=v2,
        status='UNDER_REVIEW',
        match_score=88.0,
        readiness_at_submission=85.0,
    )

    Complaint.objects.create(
        complainant=p3,
        agency=agency_profiles[3],
        category='ILLEGAL_FEE',
        subject='Broker claiming affiliation with Sunrise Agency requested 80,000 ETB cash upfront',
        description='An unverified agent claiming to represent Sunrise Agency demanded cash deposit for an expedited Dubai visa without receipt.',
        status='UNDER_INVESTIGATION',
    )

    print("Successfully seeded all EIECS records including TVET Centers!")

if __name__ == '__main__':
    run_seed()
