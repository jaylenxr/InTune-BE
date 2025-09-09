from django.db import models
from .user import User
from .mediatype import MediaType

class Media(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.ForeignKey(MediaType, on_delete=models.CASCADE)
    title = models.CharField(max_length=250)
    creator = models.CharField(max_length=75)
    description = models.TextField(blank=True, null=True)
    link_url = models.URLField(max_length=300, blank=True, null=True)
    thumbnail_url = models.URLField(blank=True)
    source = models.CharField(max_length=50, blank=True)
    created_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.title