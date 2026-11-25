from django.db import models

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
