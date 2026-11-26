from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import User, JobSeekerProfile, AgencyProfile
from .forms import UserLoginForm, JobSeekerRegistrationForm, AgencyRegistrationForm
from recruitment.models import Application, JobVacancy

def login_view(request):
    """Handles User authentication with role-based dashboard routing."""
    if request.user.is_authenticated:
        return redirect_user_by_role(request.user)

    next_url = request.GET.get('next', '')
    form = UserLoginForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        username_input = form.cleaned_data['username'].strip()
        password_input = form.cleaned_data['password']

        # Allow login by username or email
        user = authenticate(request, username=username_input, password=password_input)
        if user is None:
            # Check if username_input is an email
            try:
                user_obj = User.objects.get(email__iexact=username_input)
                user = authenticate(request, username=user_obj.username, password=password_input)
            except User.DoesNotExist:
                user = None

        if user is not None:
            if not user.is_active:
                messages.error(request, "This account has been deactivated. Please contact MoLS support.")
            else:
                login(request, user)
                messages.success(request, f"Welcome back, {user.get_full_name() or user.username}! You are signed in as {user.get_role_display()}.")
                if next_url:
                    return redirect(next_url)
                return redirect_user_by_role(user)
        else:
            messages.error(request, "Invalid username/email or password. Please check your credentials.")

    return render(request, 'login.html', {
        'form': form,
        'next': next_url
    })


def register_view(request):
    """Handles multi-role registration for Job Seekers and Employment Agencies."""
    if request.user.is_authenticated:
        return redirect_user_by_role(request.user)

    requested_role = request.GET.get('role')
    active_tab = requested_role if requested_role in ('seeker', 'agency') else 'seeker'
    show_role_picker = request.method == 'GET' and requested_role not in ('seeker', 'agency')
    seeker_form = JobSeekerRegistrationForm(prefix='seeker')
    agency_form = AgencyRegistrationForm(prefix='agency')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'register_seeker':
            active_tab = 'seeker'
            seeker_form = JobSeekerRegistrationForm(request.POST, prefix='seeker')
            if seeker_form.is_valid():
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=seeker_form.cleaned_data['username'],
                        email=seeker_form.cleaned_data['email'],
                        password=seeker_form.cleaned_data['password'],
                        phone_number=seeker_form.cleaned_data['phone_number'],
                        role='JOB_SEEKER',
                        first_name=seeker_form.cleaned_data['full_name'].split()[0],
                        last_name=' '.join(seeker_form.cleaned_data['full_name'].split()[1:]) if len(seeker_form.cleaned_data['full_name'].split()) > 1 else ''
                    )
                    JobSeekerProfile.objects.create(
                        user=user,
                        full_name=seeker_form.cleaned_data['full_name'],
                        age=seeker_form.cleaned_data['age'],
                        gender=seeker_form.cleaned_data['gender'],
                        education_level=seeker_form.cleaned_data['education_level'],
                        passport_status=seeker_form.cleaned_data['passport_status'],
                        passport_number=seeker_form.cleaned_data.get('passport_number', ''),
                        skills=seeker_form.cleaned_data.get('skills', ''),
                        phone_number=seeker_form.cleaned_data['phone_number'],
                        preferred_country=seeker_form.cleaned_data.get('preferred_country')
                    )
                    login(request, user)
                    messages.success(request, f"Welcome to EIECS, {user.first_name}! Your Job Seeker profile has been successfully created.")
                    return redirect('jobs')

        elif action == 'register_agency':
            active_tab = 'agency'
            agency_form = AgencyRegistrationForm(request.POST, prefix='agency')
            if agency_form.is_valid():
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=agency_form.cleaned_data['username'],
                        email=agency_form.cleaned_data['email'],
                        password=agency_form.cleaned_data['password'],
                        phone_number=agency_form.cleaned_data['contact_phone'],
                        role='AGENCY'
                    )
                    AgencyProfile.objects.create(
                        user=user,
                        agency_name=agency_form.cleaned_data['agency_name'],
                        license_number=agency_form.cleaned_data['license_number'],
                        office_address=agency_form.cleaned_data['office_address'],
                        contact_phone=agency_form.cleaned_data['contact_phone'],
                        contact_email=agency_form.cleaned_data['email'],
                        verification_status='PENDING'
                    )
                    login(request, user)
                    messages.success(request, f"Welcome, {agency_form.cleaned_data['agency_name']}! Agency registration submitted and pending MoLS license verification.")
                    return redirect('agencies')

    return render(request, 'register.html', {
        'seeker_form': seeker_form,
        'agency_form': agency_form,
        'active_tab': active_tab,
        'show_role_picker': show_role_picker
    })


def logout_view(request):
    """Logs out the active user and redirects to the landing page."""
    logout(request)
    messages.info(request, "You have been safely signed out from the EIECS portal.")
    return redirect('home')


@login_required(login_url='login')
def profile_view(request):
    """User profile overview and account settings."""
    user = request.user
    if user.is_regulatory_admin():
        dashboard_role = 'admin'
    elif user.is_agency():
        dashboard_role = 'agency'
    else:
        dashboard_role = 'job_seeker'
    context = {'user': user, 'dashboard_role': dashboard_role}

    if user.is_job_seeker():
        profile, created = JobSeekerProfile.objects.get_or_create(user=user, defaults={'full_name': user.username})
        applications = Application.objects.filter(job_seeker=profile).select_related('job', 'job__agency', 'job__country')
        context.update({
            'profile': profile,
            'applications': applications,
            'application_count': applications.count(),
        })
    elif user.is_agency():
        profile, created = AgencyProfile.objects.get_or_create(user=user, defaults={'agency_name': user.username, 'license_number': f'MOLS-{user.id}'})
        vacancies = JobVacancy.objects.filter(agency=profile)
        context.update({
            'profile': profile,
            'vacancies': vacancies,
            'vacancy_count': vacancies.count(),
        })

    # Handle profile updates
    if request.method == 'POST':
        if user.is_job_seeker():
            profile.phone_number = request.POST.get('phone_number', profile.phone_number)
            profile.skills = request.POST.get('skills', profile.skills)
            profile.languages = request.POST.get('languages', profile.languages)
            profile.passport_number = request.POST.get('passport_number', profile.passport_number)
            passport_status = request.POST.get('passport_status')
            if passport_status in dict(JobSeekerProfile.PASSPORT_STATUS_CHOICES):
                profile.passport_status = passport_status
            profile.save()
            messages.success(request, "Your Job Seeker profile has been updated successfully.")
            return redirect('profile')
        elif user.is_agency():
            profile.contact_phone = request.POST.get('contact_phone', profile.contact_phone)
            profile.office_address = request.POST.get('office_address', profile.office_address)
            profile.contact_email = request.POST.get('contact_email', profile.contact_email)
            profile.save()
            messages.success(request, "Your Agency profile has been updated successfully.")
            return redirect('profile')

    return render(request, 'profile.html', context)


def redirect_user_by_role(user):
    """Helper to route users to role-relevant sections."""
    if user.role == 'ADMIN' or user.is_superuser:
        return redirect('dashboard')
    elif user.role == 'AGENCY':
        return redirect('agencies')
    else:
        return redirect('jobs')
