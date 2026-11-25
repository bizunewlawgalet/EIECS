from django.db import models
from accounts.models import User, JobSeekerProfile, AgencyProfile
from catalog.models import Country, JobCategory

class ApplicantDocument(models.Model):
    DOC_TYPE_CHOICES = (
        ('PASSPORT', 'Biometric Passport Scan'),
        ('MEDICAL_GAMCA', 'GAMCA Medical Report'),
        ('DRIVING_LICENSE', 'Driving License Certificate'),
        ('TVET_COC', 'TVET / COC Occupational Certificate'),
        ('POLICE_CLEARANCE', 'Police Criminal Clearance'),
        ('OTHER', 'Other Supporting Document'),
    )
    STATUS_CHOICES = (
        ('VERIFIED', 'Verified / Completed'),
        ('PENDING_AUDIT', 'Pending Audit'),
        ('EXPIRED', 'Expired / Needs Renewal'),
        ('REJECTED', 'Rejected / Illegible'),
    )

    job_seeker = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='documents')
    doc_type = models.CharField(max_length=30, choices=DOC_TYPE_CHOICES)
    document_name = models.CharField(max_length=150)
    file_path = models.CharField(max_length=255, default='documents/sample_doc.pdf')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='VERIFIED')
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.job_seeker.full_name} - {self.get_doc_type_display()} [{self.status}]"


class JobVacancy(models.Model):
    STATUS_CHOICES = (
        ('OPEN', 'Open for Applications'),
        ('CLOSED', 'Closed / Quota Filled'),
        ('SUSPENDED', 'Suspended by Regulator'),
    )

    agency = models.ForeignKey(AgencyProfile, on_delete=models.CASCADE, related_name='vacancies')
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='vacancies')
    category = models.ForeignKey(JobCategory, on_delete=models.CASCADE, related_name='vacancies')
    title = models.CharField(max_length=200)
    open_positions = models.PositiveIntegerField(default=10)
    salary_monthly = models.CharField(max_length=50, default='1,800 - 2,500 AED / Month')
    contract_years = models.PositiveIntegerField(default=2)
    accommodation_provided = models.BooleanField(default=True)
    food_provided_or_allowance = models.BooleanField(default=True)
    passport_retention_prohibited = models.BooleanField(
        default=True, 
        help_text="Clause confirming employer/agency will NOT confiscate passport."
    )
    overtime_available = models.BooleanField(default=True)
    job_description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    deadline = models.DateField(null=True, blank=True)
    posted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.country.name}) - {self.agency.agency_name}"

    class Meta:
        verbose_name_plural = "Job Vacancies"


class Application(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Initial Screening'),
        ('UNDER_REVIEW', 'Under Review by Agency'),
        ('SHORTLISTED', 'Shortlisted for Interview'),
        ('APPROVED', 'Approved / Offer Issued'),
        ('REJECTED', 'Application Rejected'),
        ('COMPLETED', 'Placement Completed & Cleared'),
    )

    job_seeker = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(JobVacancy, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    match_score = models.FloatField(default=85.0)
    readiness_at_submission = models.FloatField(default=90.0)
    rejection_reason = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.job_seeker.full_name} -> {self.job.title} [{self.status}]"


class RequirementStatusRecord(models.Model):
    STATUS_CHOICES = (
        ('COMPLETED', 'Completed'),
        ('MISSING', 'Missing'),
        ('PENDING', 'Pending Verification'),
        ('EXPIRED', 'Expired'),
    )

    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='requirement_statuses')
    req_name = models.CharField(max_length=150)
    req_source = models.CharField(max_length=50, default='Country Requirement')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='COMPLETED')
    is_hard_blocker = models.BooleanField(default=True)
    action_note = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"App #{self.application.id}: {self.req_name} ({self.status})"


class InAppMessage(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Msg from {self.sender.username} to {self.recipient.username}"


class Complaint(models.Model):
    STATUS_CHOICES = (
        ('SUBMITTED', 'Submitted & Queued'),
        ('UNDER_INVESTIGATION', 'Under Investigation by MoLS Admin'),
        ('RESOLVED', 'Resolved & Action Taken'),
        ('DISMISSED', 'Dismissed / Inadmissible'),
    )
    CATEGORY_CHOICES = (
        ('ILLEGAL_FEE', 'Demanding Illegal / Extra Recruitment Fees'),
        ('CONTRACT_ALTERATION', 'Contract Terms Altered / Discrepancy'),
        ('PASSPORT_RETENTION', 'Illegal Confiscation of Passport / ID'),
        ('UNAUTHORIZED_AGENCY', 'Unlicensed or Suspended Broker Activity'),
        ('HARASSMENT', 'Harassment or Misleading Information'),
        ('OTHER', 'Other Grievance'),
    )

    complainant = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='complaints')
    agency = models.ForeignKey(AgencyProfile, on_delete=models.CASCADE, related_name='complaints')
    application = models.ForeignKey(Application, on_delete=models.SET_NULL, null=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='ILLEGAL_FEE')
    subject = models.CharField(max_length=200)
    description = models.TextField()
    evidence_file = models.CharField(max_length=255, blank=True, default='complaints/evidence_sample.pdf')
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='SUBMITTED')
    admin_action_taken = models.TextField(blank=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Complaint: {self.subject} against {self.agency.agency_name} [{self.status}]"
