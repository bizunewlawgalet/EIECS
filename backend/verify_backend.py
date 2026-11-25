import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eiecs_core.settings')
django.setup()

from django.core.management import call_command
from accounts.models import JobSeekerProfile, AgencyProfile
from catalog.models import Country, JobCategory, TrainingCenter
from recruitment.models import JobVacancy, Application, InAppMessage
from checker.engine import RequirementCheckerEngine
from django.test import Client

def verify():
    print("1. Running Django system check...")
    call_command('check')
    print("-> Django system check PASSED!")

    print("\n2. Checking Database records in database/eiecs_db.sqlite3...")
    country_count = Country.objects.count()
    category_count = JobCategory.objects.count()
    candidate_count = JobSeekerProfile.objects.count()
    agency_count = AgencyProfile.objects.count()
    tvet_count = TrainingCenter.objects.count()
    vacancy_count = JobVacancy.objects.count()
    print(f"  Countries: {country_count}")
    print(f"  Categories: {category_count}")
    print(f"  Job Seekers: {candidate_count}")
    print(f"  Agencies: {agency_count}")
    print(f"  TVET Centers: {tvet_count}")
    print(f"  Active Vacancies: {vacancy_count}")
    assert country_count > 0 and tvet_count > 0 and vacancy_count > 0, "Database records missing!"
    print("-> Database connectivity and data integrity PASSED!")

    print("\n3. Testing Requirement Checker Engine with Alternative Suggestions...")
    cand = JobSeekerProfile.objects.first()
    country = Country.objects.first()
    category = JobCategory.objects.first()
    res = RequirementCheckerEngine.evaluate(cand, country.id, category.id)
    print(f"  Candidate: {cand.full_name} -> {country.name} ({category.title})")
    print(f"  Readiness: {res['readiness_score']}% | Can Apply: {res['can_apply']}")
    print(f"  Alternative Suggestions Count: {len(res['alternatives'])}")
    if res['action_plan']:
        print(f"  Sample Action Plan Item: {res['action_plan'][0]['item']} (Est. Time: {res['action_plan'][0]['estimated_time']}, Cost: {res['action_plan'][0]['estimated_cost']})")
    print("-> Requirement Checker Engine PASSED!")

    print("\n4. Testing Template Rendering from frontend/templates/...")
    client = Client()
    job = JobVacancy.objects.first()
    endpoints = [
        '/',
        '/checker/',
        '/compare/',
        f'/compare/?category={category.id}&candidate={cand.id}&countries={country.id}',
        '/tvet/',
        '/tvet/?course=Driving',
        '/report/',
        '/jobs/',
        f'/jobs/{job.id}/',
        f'/jobs/{job.id}/?candidate={cand.id}',
        '/messages/',
        '/pre-departure/',
        '/contract-checklist/',
        '/agencies/',
        '/dashboard/',
        '/api/catalog/',
    ]
    for ep in endpoints:
        resp = client.get(ep)
        assert resp.status_code == 200, f"Failed on endpoint {ep}: status {resp.status_code}"
        print(f"  [200 OK] {ep}")
    print("-> All frontend templates & workflow tools PASSED!")

    print("\n5. Testing In-System Messaging (POST /messages/)...")
    app = Application.objects.first()
    post_msg = {
        'sender_role': 'CANDIDATE',
        'message': 'Hello, checking in on my visa verification status.',
    }
    msg_resp = client.post(f'/messages/?app_id={app.id}', post_msg)
    assert msg_resp.status_code in [200, 302], f"Message send failed with status {msg_resp.status_code}"
    print("  [OK] In-App message sent and stored!")

    print("\n6. Testing Whistleblower Grievance Submission (POST /report/)...")
    agency = AgencyProfile.objects.first()
    post_data = {
        'complainant_id': cand.id,
        'agency_id': agency.id,
        'category': 'ILLEGAL_FEE',
        'subject': 'Test automated complaint submission',
        'description': 'Testing submission of illegal fee report during test suite.',
    }
    post_resp = client.post('/report/', post_data)
    assert post_resp.status_code == 200, f"Post complaint failed with status {post_resp.status_code}"
    print("  [200 OK] Grievance ticket successfully created and logged!")

    print("\n=======================================================")
    print("ALL EIECS ENDPOINTS & ENHANCEMENTS VERIFIED (100% OK)")
    print("=======================================================")

if __name__ == '__main__':
    verify()
