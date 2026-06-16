from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class ReviewSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='review_sessions')
    pr_url = models.URLField(max_length=500)
    repo_name = models.CharField(max_length=200, blank=True)
    pr_number = models.IntegerField(blank=True, null=True)
    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.IntegerField(default=0)
    fatigue_warning_shown = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        if self.end_time and not self.duration_minutes:
            delta = self.end_time - self.start_time
            self.duration_minutes = max(1, int(delta.total_seconds() / 60))
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.user.username} - {self.repo_name}#{self.pr_number} - {self.duration_minutes}min"