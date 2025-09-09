from django.db import models

class User(models.Model):

    uid = models.CharField(max_length=60, unique=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    username = models.CharField(max_length=100, unique=True)
    date_joined = models.DateField(auto_now=True)


    def __str__(self):
        return self.username