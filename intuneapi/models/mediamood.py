from django.db import models
from .media import Media
from .mood import Mood

class MediaMood(models.Model):
    media = models.ForeignKey(Media, on_delete=models.CASCADE)
    mood = models.ForeignKey(Mood, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.media.title} - {self.mood.name}"