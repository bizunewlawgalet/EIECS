from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from accounts.models import JobSeekerProfile, AgencyProfile, User
from catalog.models import Country, JobCategory, CountryRequirement, JobRequirement, TrainingCenter
from recruitment.models import (
    JobVacancy, 
    Application, 
    ApplicantDocument, 
    Complaint, 
    RequirementStatusRecord, 
    InAppMessage
)
from .engine import RequirementCheckerEngine

def home_view(request):
    countries = Country.objects.filter(is_active=True)
    categories = JobCategory.objects.all()
    verified_agencies = AgencyProfile.objects.filter(verification_status='VERIFIED')[:6]
    featured_jobs = JobVacancy.objects.filter(status='OPEN')[:6]
    
    context = {
        'countries': countries,
        'categories': categories,
        'agencies': verified_agencies,
        'jobs': featured_jobs,
        'total_verified_agencies': AgencyProfile.objects.filter(verification_status='VERIFIED').count(),
        'total_active_jobs': JobVacancy.objects.filter(status='OPEN').count(),
        'total_job_seekers': JobSeekerProfile.objects.count(),
    }
    return render(request, 'home.html', context)


def checker_view(request):
    countries = Country.objects.filter(is_active=True)
    categories = JobCategory.objects.all()
    candidates = JobSeekerProfile.objects.all()

    selected_country_id = request.GET.get('country')
    selected_category_id = request.GET.get('category')
    selected_candidate_id = request.GET.get('candidate')

    result = None
    if selected_country_id and selected_category_id:
        if selected_candidate_id:
            candidate = get_object_or_404(JobSeekerProfile, id=selected_candidate_id)
        else:
            candidate = JobSeekerProfile.objects.first()

        if candidate:
            result = RequirementCheckerEngine.evaluate(candidate, selected_country_id, selected_category_id)

    context = {
        'countries': countries,
        'categories': categories,
        'candidates': candidates,
        'selected_country_id': int(selected_country_id) if selected_country_id else None,
        'selected_category_id': int(selected_category_id) if selected_category_id else None,
        'selected_candidate_id': int(selected_candidate_id) if selected_candidate_id else None,
        'result': result,
    }
    return render(request, 'checker.html', context)


def country_compare_view(request):
    categories = JobCategory.objects.all()
    all_countries = Country.objects.filter(is_active=True)
    candidates = JobSeekerProfile.objects.all()

    selected_category_id = request.GET.get('category') or (categories.first().id if categories.exists() else None)
    selected_candidate_id = request.GET.get('candidate') or (candidates.first().id if candidates.exists() else None)
    selected_country_ids = request.GET.getlist('countries')

    if not selected_country_ids:
        default_codes = ['UAE', 'KSA', 'QAT']
        selected_country_ids = list(Country.objects.filter(code__in=default_codes).values_list('id', flat=True))

    selected_category = JobCategory.objects.get(id=selected_category_id) if selected_category_id else None
    candidate = JobSeekerProfile.objects.get(id=selected_candidate_id) if selected_candidate_id else JobSeekerProfile.objects.first()

    comparisons = []
    if selected_category and candidate:
        for cid in selected_country_ids:
            try:
                eval_res = RequirementCheckerEngine.evaluate(candidate, cid, selected_category.id)
                country_obj = Country.objects.get(id=cid)
                vacancies_count = JobVacancy.objects.filter(country=country_obj, category=selected_category, status='OPEN').count()
                comparisons.append({
                    'country': country_obj,
                    'eval': eval_res,
                    'vacancies_count': vacancies_count,
                })
            except Exception:
                continue

    context = {
        'categories': categories,
        'all_countries': all_countries,
        'candidates': candidates,
        'selected_category': selected_category,
        'selected_candidate': candidate,
        'selected_country_ids': [int(x) for x in selected_country_ids if str(x).isdigit()],
        'comparisons': comparisons,
    }
    return render(request, 'compare.html', context)


def tvet_directory_view(request):
    centers = TrainingCenter.objects.all()
    course_filter = request.GET.get('course', '')
    if course_filter:
        centers = centers.filter(courses_offered__icontains=course_filter)

    return render(request, 'tvet_directory.html', {
        'centers': centers,
        'selected_course': course_filter,
    })


def report_complaint_view(request):
    agencies = AgencyProfile.objects.all()
    candidates = JobSeekerProfile.objects.all()

    if request.method == 'POST':
        complainant_id = request.POST.get('complainant_id')
        agency_id = request.POST.get('agency_id')
        category = request.POST.get('category')
        subject = request.POST.get('subject')
        description = request.POST.get('description')

        complainant = JobSeekerProfile.objects.get(id=complainant_id) if complainant_id else JobSeekerProfile.objects.first()
        agency = AgencyProfile.objects.get(id=agency_id) if agency_id else AgencyProfile.objects.first()

        complaint = Complaint.objects.create(
            complainant=complainant,
            agency=agency,
            category=category,
            subject=subject,
            description=description,
            status='SUBMITTED',
        )
        return render(request, 'report_success.html', {'complaint': complaint})

    return render(request, 'report_complaint.html', {
        'agencies': agencies,
        'candidates': candidates,
    })


def job_board_view(request):
    country_filter = request.GET.get('country')
    category_filter = request.GET.get('category')

    vacancies = JobVacancy.objects.filter(status='OPEN', agency__verification_status='VERIFIED')

    if country_filter:
        vacancies = vacancies.filter(country_id=country_filter)
    if category_filter:
        vacancies = vacancies.filter(category_id=category_filter)

    countries = Country.objects.filter(is_active=True)
    categories = JobCategory.objects.all()

    return render(request, 'job_board.html', {
        'vacancies': vacancies,
        'countries': countries,
        'categories': categories,
        'selected_country': int(country_filter) if country_filter else '',
        'selected_category': int(category_filter) if category_filter else '',
        'dashboard_role': 'job_seeker' if request.user.is_authenticated and request.user.is_job_seeker() else '',
    })


def job_detail_view(request, job_id):
    """
    Section 6.9 & 7.2: Full vacancy details with Contract Verification Checklist & Application submission.
    """
    job = get_object_or_404(JobVacancy, id=job_id)
    candidates = JobSeekerProfile.objects.all()

    selected_candidate_id = request.GET.get('candidate')
    candidate = JobSeekerProfile.objects.get(id=selected_candidate_id) if selected_candidate_id else JobSeekerProfile.objects.first()

    eval_result = None
    match_score = None
    already_applied = False
    existing_application = None

    if candidate:
        eval_result = RequirementCheckerEngine.evaluate(candidate, job.country.id, job.category.id)
        match_score = RequirementCheckerEngine.calculate_match_score(candidate, job)
        existing_application = Application.objects.filter(job_seeker=candidate, job=job).first()
        already_applied = (existing_application is not None)

    # Handle application submission
    if request.method == 'POST':
        cand_id = request.POST.get('candidate_id')
        cand_submitting = get_object_or_404(JobSeekerProfile, id=cand_id)
        
        # Verify eligibility
        sub_eval = RequirementCheckerEngine.evaluate(cand_submitting, job.country.id, job.category.id)
        if not sub_eval['can_apply']:
            return render(request, 'application_result.html', {
                'success': False,
                'job': job,
                'candidate': cand_submitting,
                'eval_result': sub_eval,
                'message': 'Application could not be submitted because mandatory legal prerequisites are missing.',
            })

        sub_match = RequirementCheckerEngine.calculate_match_score(cand_submitting, job)
        new_app, created = Application.objects.get_or_create(
            job_seeker=cand_submitting,
            job=job,
            defaults={
                'status': 'PENDING',
                'match_score': sub_match,
                'readiness_at_submission': sub_eval['readiness_score'],
            }
        )

        # Audit RequirementStatus records
        for item in sub_eval['evaluated_items']:
            RequirementStatusRecord.objects.create(
                application=new_app,
                req_name=item['name'],
                req_source=item['source'],
                status=item['status'],
                is_hard_blocker=item['is_mandatory'],
                action_note=item['action_guidance'],
            )

        # Send automated confirmation message from agency
        InAppMessage.objects.create(
            application=new_app,
            sender=job.agency.user,
            recipient=cand_submitting.user,
            message=f"Greetings {cand_submitting.full_name}, we have received your verified dossier for '{job.title}'. Your match score is {sub_match}%. Our recruitment team will review your application shortly.",
        )

        return render(request, 'application_result.html', {
            'success': True,
            'job': job,
            'candidate': cand_submitting,
            'application': new_app,
            'eval_result': sub_eval,
            'match_score': sub_match,
        })

    return render(request, 'job_detail.html', {
        'job': job,
        'candidates': candidates,
        'selected_candidate': candidate,
        'eval_result': eval_result,
        'match_score': match_score,
        'already_applied': already_applied,
        'existing_application': existing_application,
    })


def messages_view(request):
    """
    Section 6.11: Candidate-Agency In-System Messaging Portal.
    """
    applications = Application.objects.all().order_by('-updated_at')
    selected_app_id = request.GET.get('app_id')

    active_app = None
    if selected_app_id:
        active_app = get_object_or_404(Application, id=selected_app_id)
    elif applications.exists():
        active_app = applications.first()

    chat_messages = []
    if active_app:
        chat_messages = InAppMessage.objects.filter(application=active_app).order_by('sent_at')

    # Handle sending reply
    if request.method == 'POST' and active_app:
        sender_role = request.POST.get('sender_role', 'CANDIDATE')
        msg_text = request.POST.get('message', '').strip()

        if msg_text:
            if sender_role == 'AGENCY':
                sender = active_app.job.agency.user
                recipient = active_app.job_seeker.user
            else:
                sender = active_app.job_seeker.user
                recipient = active_app.job.agency.user

            InAppMessage.objects.create(
                application=active_app,
                sender=sender,
                recipient=recipient,
                message=msg_text,
            )
            return redirect(f'/messages/?app_id={active_app.id}')

    return render(request, 'messages.html', {
        'applications': applications,
        'active_app': active_app,
        'chat_messages': chat_messages,
    })


def pre_departure_view(request):
    """
    Section 7.3: Comprehensive Pre-Departure Orientation & Consular Embassy Directory.
    """
    countries = Country.objects.filter(is_active=True)
    return render(request, 'pre_departure.html', {
        'countries': countries,
    })


def contract_checklist_view(request):
    """
    Section 7.2: Standard Contract Verification Checklist.
    """
    return render(request, 'contract_checklist.html')


def agency_portal_view(request):
    agencies = AgencyProfile.objects.all().order_by('-verified_at')
    applications = Application.objects.all().order_by('-applied_at')[:10]
    return render(request, 'agency_portal.html', {
        'agencies': agencies,
        'applications': applications,
        'dashboard_role': 'agency' if request.user.is_authenticated and request.user.is_agency() else '',
    })


def admin_dashboard_view(request):
    pending_agencies = AgencyProfile.objects.filter(verification_status='PENDING')
    verified_agencies = AgencyProfile.objects.filter(verification_status='VERIFIED')
    complaints = Complaint.objects.all().order_by('-created_at')
    applications = Application.objects.all().order_by('-applied_at')[:8]

    return render(request, 'admin_dashboard.html', {
        'pending_agencies': pending_agencies,
        'verified_agencies': verified_agencies,
        'complaints': complaints,
        'applications': applications,
        'total_complaints': complaints.count(),
        'dashboard_role': 'admin' if request.user.is_authenticated and request.user.is_regulatory_admin() else '',
    })


# ==================== REST API ENDPOINTS ====================

@api_view(['GET'])
def api_check_requirements(request):
    country_id = request.GET.get('country_id')
    category_id = request.GET.get('category_id')
    candidate_id = request.GET.get('candidate_id')

    if not country_id or not category_id:
        return Response(
            {'error': 'country_id and category_id are required parameters.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        candidate = JobSeekerProfile.objects.get(id=candidate_id) if candidate_id else JobSeekerProfile.objects.first()
        if not candidate:
            return Response({'error': 'No candidate profile found in database.'}, status=status.HTTP_404_NOT_FOUND)

        eval_result = RequirementCheckerEngine.evaluate(candidate, country_id, category_id)
        return Response(eval_result, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def api_catalog_summary(request):
    countries = list(Country.objects.filter(is_active=True).values('id', 'name', 'code', 'flag_emoji', 'min_age', 'max_age'))
    categories = list(JobCategory.objects.all().values('id', 'title', 'icon', 'min_education'))
    return Response({'countries': countries, 'job_categories': categories})
