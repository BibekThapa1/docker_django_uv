from django.db import models

# Create your models here.
class Some(models.Model):
    name = models.CharField(max_length=20)
    classes = models.CharField(max_length=10)
    thing = models.CharField(max_length=10) 