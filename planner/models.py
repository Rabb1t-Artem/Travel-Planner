from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class TravelProject(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    start_date = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def refresh_completion(self):
        places = self.places.all()
        if places.exists() and all(p.is_visited for p in places):
            self.is_completed = True
        else:
            self.is_completed = False
        self.save(update_fields=['is_completed'])


class ProjectPlace(models.Model):
    project = models.ForeignKey(TravelProject, on_delete=models.CASCADE, related_name='places')
    external_id = models.IntegerField()
    title = models.CharField(max_length=512)
    artist = models.CharField(max_length=512, blank=True, default='')
    image_url = models.URLField(blank=True, default='')
    notes = models.TextField(blank=True, default='')
    is_visited = models.BooleanField(default=False)
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('project', 'external_id')
        ordering = ['added_at']

    def __str__(self):
        return f'{self.title} ({self.project.name})'

