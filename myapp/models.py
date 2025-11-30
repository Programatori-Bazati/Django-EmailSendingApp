from django.db import models

# Create your models here.

class EmailsSent(models.Model):
    email = models.EmailField()
    number = models.FloatField()