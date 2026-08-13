from django.db import models
from intuneapi.models import User, Media

class Playlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    moods = models.ManyToManyField('Mood', blank=True)
    favorites = models.ManyToManyField(User, related_name='favorite_playlists', blank=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateField(auto_now_add=True)
    updated_at = models.DateField(auto_now=True)


    def __str__(self):
        return self.name
