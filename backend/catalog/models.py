from django.db import models

class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)
    flag_emoji = models.CharField(max_length=10, default='🌍')
    min_age = models.PositiveIntegerField(default=21)
    max_age = models.PositiveIntegerField(default=45)
    embassy_contact = models.TextField(blank=True, default='Embassy hotline: +971-4-0000000 / consular@mfa.gov.et')
    overview = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.flag_emoji} {self.name}"

    class Meta:
        verbose_name_plural = "Countries"


class JobCategory(models.Model):
    title = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='bi-briefcase')
    min_education = models.CharField(max_length=50, default='Secondary School')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name_plural = "Job Categories"


class CountryRequirement(models.Model):
    RULE_TYPE_CHOICES = (
        ('PASSPORT', 'Biometric Passport (> 6 months validity)'),
        ('MEDICAL', 'Medical Fitness Certificate (GAMCA / Authorized)'),
        ('AGE', 'Age Limit Criteria'),
        ('POLICE', 'Police Clearance / Fingerprint Record'),
        ('ATTESTATION', 'Document Attestation (MFA / MoLS)'),
        ('CONTRACT', 'Standard Employment Contract & Bilateral MoLS Clearance'),
        ('LANGUAGE', 'Language Basic Proficiency'),
    )

    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='country_requirements')
    name = models.CharField(max_length=150)
    rule_type = models.CharField(max_length=30, choices=RULE_TYPE_CHOICES, default='PASSPORT')
    description = models.TextField(blank=True)
    is_mandatory = models.BooleanField(default=True, help_text="True = Hard Blocker, False = Soft Requirement")
    weight = models.FloatField(default=1.0)
    action_guidance = models.CharField(
        max_length=255, 
        blank=True, 
        default='Apply at nearest Immigration and Citizenship Service (ICS) office.'
    )

    def __str__(self):
        return f"[{self.country.name}] {self.name} ({'Mandatory' if self.is_mandatory else 'Soft'})"


class JobRequirement(models.Model):
    job_category = models.ForeignKey(JobCategory, on_delete=models.CASCADE, related_name='job_requirements')
    skill_name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_mandatory = models.BooleanField(default=True)
    weight = models.FloatField(default=1.0)
    action_guidance = models.CharField(
        max_length=255, 
        blank=True, 
        default='Obtain recognized COC or TVET Certificate from regional training center.'
    )

    def __str__(self):
        return f"[{self.job_category.title}] {self.skill_name}"


class TrainingCenter(models.Model):
    name = models.CharField(max_length=200)
    city_subcity = models.CharField(max_length=150, default='Addis Ababa')
    phone = models.CharField(max_length=50, default='+251-11-0000000')
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    courses_offered = models.TextField(help_text="Comma-separated or list of courses")
    accreditation_status = models.CharField(max_length=100, default='MoLS & TVET Agency Accredited')
    estimated_duration_weeks = models.PositiveIntegerField(default=4)
    estimated_cost_etb = models.CharField(max_length=50, default='Free / Subsidized')

    def __str__(self):
        return f"{self.name} ({self.city_subcity})"

