from django.db import models

# Create your models here.
class Resume(models.Model):
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    summary = models.TextField(null=True, blank=True)
    skills = models.JSONField(null=True, blank=True)
    suggestions = models.JSONField(null=True, blank=True)

    