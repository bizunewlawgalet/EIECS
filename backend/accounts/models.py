from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('JOB_SEEKER', 'Job Seeker'),
        ('AGENCY', 'Employment Agency'),
        ('ADMIN', 'System / Regulatory Admin'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='JOB_SEEKER')
    phone_number = models.CharField(max_length=20, blank=True, null=True)

    def is_job_seeker(self):
        return self.role == 'JOB_SEEKER'

    def is_agency(self):
        return self.role == 'AGENCY'

    def is_regulatory_admin(self):
        return self.role == 'ADMIN' or self.is_superuser


class JobSeekerProfile(models.Model):
    GENDER_CHOICES = (
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
    )
    EDUCATION_CHOICES = (
        ('PRIMARY', 'Primary School (1-8)'),
        ('SECONDARY', 'Secondary / High School (9-12)'),
        ('TVET_CERTIFICATE', 'TVET / Vocational Certificate (Level I-IV)'),
        ('DIPLOMA', 'College Diploma'),
        ('BACHELORS', "Bachelor's Degree"),
        ('MASTERS_ABOVE', "Master's or Above"),
    )
    PASSPORT_STATUS_CHOICES = (
        ('VALID', 'Valid Biometric Passport (> 6 months)'),
        ('EXPIRING_SOON', 'Expiring Soon (< 6 months)'),
        ('EXPIRED', 'Expired'),
        ('NOT_ISSUED', 'No Passport / Not Yet Issued'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='job_seeker_profile')
    full_name = models.CharField(max_length=150)
    age = models.PositiveIntegerField(default=24)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='MALE')
    address = models.CharField(max_length=255, default='Addis Ababa, Ethiopia')
    phone_number = models.CharField(max_length=25, default='+251911000000')
    education_level = models.CharField(max_length=30, choices=EDUCATION_CHOICES, default='SECONDARY')
    years_experience = models.PositiveIntegerField(default=2)
    skills = models.TextField(blank=True, default='Basic customer service, English communication')
    languages = models.CharField(max_length=200, default='Amharic, Basic English')
    passport_status = models.CharField(max_length=25, choices=PASSPORT_STATUS_CHOICES, default='VALID')
    passport_number = models.CharField(max_length=30, blank=True, default='EP0000000')
    preferred_country = models.ForeignKey('catalog.Country', on_delete=models.SET_NULL, null=True, blank=True)
    preferred_job_category = models.ForeignKey('catalog.JobCategory', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} ({self.user.username})"


class AgencyProfile(models.Model):
    VERIFICATION_STATUS_CHOICES = (
        ('PENDING', 'Pending Administrative Review'),
        ('VERIFIED', 'Verified & Licensed'),
        ('REJECTED', 'Application Rejected'),
        ('SUSPENDED', 'License Suspended / Blacklisted'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='agency_profile')
    agency_name = models.CharField(max_length=200)
    license_number = models.CharField(max_length=100, unique=True)
    license_issue_date = models.DateField(null=True, blank=True)
    license_expiry_date = models.DateField(null=True, blank=True)
    verification_status = models.CharField(max_length=20, choices=VERIFICATION_STATUS_CHOICES, default='PENDING')
    office_address = models.CharField(max_length=255, default='Bole Sub-City, Addis Ababa, Ethiopia')
    contact_phone = models.CharField(max_length=30, default='+251116000000')
    contact_email = models.EmailField(blank=True)
    declared_fee_schedule = models.TextField(blank=True, default='All recruitment and visa costs covered by employer under bilateral labor agreement.')
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_agencies')
    verified_at = models.DateTimeField(null=True, blank=True)
    is_active_recruiter = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.agency_name} [{self.license_number}] - {self.verification_status}"
