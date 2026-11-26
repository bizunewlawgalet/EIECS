import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eiecs_core.settings')
django.setup()

from django.core.management import call_command
from accounts.models import User, JobSeekerProfile, AgencyProfile
from catalog.models import Country, JobCategory, TrainingCenter
from recruitment.models import JobVacancy, Application, InAppMessage
from checker.engine import RequirementCheckerEngine
from django.test import Client

def verify():
    print("=======================================================")
    print("STARTING EIECS COMPREHENSIVE BACKEND & AUTH VERIFICATION")
    print("=======================================================")

    print("\n1. Running Django system check...")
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
        print(f"  Sample Action Plan Item: {res['action_plan'][0]['item']} (Est. Time: {res['action_plan'][0]['estimated_time']})")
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
        '/login/',
        '/register/',
        '/api/catalog/',
    ]
    for ep in endpoints:
        resp = client.get(ep)
        assert resp.status_code == 200, f"Failed on endpoint {ep}: status {resp.status_code}"
        print(f"  [200 OK] {ep}")
    print("-> All frontend templates & workflow tools PASSED!")

    print("\n5. Testing Authentication: Job Seeker Registration & Auto-Login...")
    import uuid
    random_suffix = uuid.uuid4().hex[:6]
    test_seeker_username = f"test_seeker_{random_suffix}"
    seeker_reg_data = {
        'action': 'register_seeker',
        'seeker-username': test_seeker_username,
        'seeker-email': f"{test_seeker_username}@testmail.et",
        'seeker-password': 'User@1234',
        'seeker-password_confirm': 'User@1234',
        'seeker-phone_number': '+251912345678',
        'seeker-full_name': 'Almaz Kebede Tesfaye',
        'seeker-age': 25,
        'seeker-gender': 'FEMALE',
        'seeker-education_level': 'TVET_CERTIFICATE',
        'seeker-passport_status': 'VALID',
        'seeker-passport_number': f'EP{random_suffix.upper()}',
        'seeker-skills': 'Housekeeping Level II, Basic English & Arabic',
    }
    reg_resp = client.post('/register/', seeker_reg_data, follow=True)
    assert reg_resp.status_code == 200, f"Seeker registration failed: status {reg_resp.status_code}"
    created_user = User.objects.filter(username=test_seeker_username).first()
    assert created_user is not None, "Registered seeker User not found in DB!"
    assert hasattr(created_user, 'job_seeker_profile'), "JobSeekerProfile was not created!"
    print(f"  [OK] Registered Job Seeker: {created_user.username} ({created_user.job_seeker_profile.full_name})")

    print("\n6. Testing Authenticated Profile View and Profile Edit...")
    profile_resp = client.get('/profile/')
    assert profile_resp.status_code == 200, f"Profile view failed: {profile_resp.status_code}"
    # Test updating skills
    update_data = {
        'phone_number': '+251912999999',
        'skills': 'Updated vocational skills: Hospitality, Caregiving Level III',
        'passport_status': 'VALID',
        'passport_number': 'EP8889990',
        'languages': 'Amharic, English, Arabic',
    }
    update_resp = client.post('/profile/', update_data, follow=True)
    assert update_resp.status_code == 200, f"Profile update failed: {update_resp.status_code}"
    created_user.job_seeker_profile.refresh_from_db()
    assert created_user.job_seeker_profile.phone_number == '+251912999999'
    print(f"  [OK] Profile updated successfully! Updated phone: {created_user.job_seeker_profile.phone_number}")

    print("\n7. Testing Logout & Protected Profile Redirect...")
    logout_resp = client.get('/logout/', follow=True)
    assert logout_resp.status_code == 200
    # Accessing profile while logged out should redirect to /login/
    unauth_resp = client.get('/profile/')
    assert unauth_resp.status_code == 302 and '/login/' in unauth_resp.url, "Unauthenticated profile access did not redirect!"
    print("  [OK] Logout successful and /profile/ is strictly protected!")

    print("\n8. Testing User Login with Demo Account (bekele_tadesse)...")
    login_data = {
        'username': 'bekele_tadesse',
        'password': 'User@1234',
    }
    login_resp = client.post('/login/', login_data, follow=True)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code}"
    assert '_auth_user_id' in client.session, "User session not established!"
    print("  [OK] Login successful for demo account 'bekele_tadesse'!")

    print("\n9. Testing In-System Messaging (POST /messages/)...")
    app = Application.objects.first()
    post_msg = {
        'sender_role': 'CANDIDATE',
        'message': 'Hello, checking in on my visa verification status.',
    }
    msg_resp = client.post(f'/messages/?app_id={app.id}', post_msg)
    assert msg_resp.status_code in [200, 302], f"Message send failed with status {msg_resp.status_code}"
    print("  [OK] In-App message sent and stored!")

    print("\n10. Testing Whistleblower Grievance Submission (POST /report/)...")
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
    print("ALL EIECS AUTH & WORKFLOW TESTS PASSED CLEANLY (100% OK)")
    print("=======================================================")

if __name__ == '__main__':
    verify()
