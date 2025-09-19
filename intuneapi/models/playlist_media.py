from django.db import models
from intuneapi.models import Playlist, Media

class PlaylistMedia(models.Model):
  playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
  media = models.ForeignKey(Media, on_delete=models.CASCADE)
  position = models.PositiveIntegerField(default=0)

  class Meta:
    ordering = ['position']

  def __str__(self):
    return f"{self.playlist.name} - {self.media.title}"