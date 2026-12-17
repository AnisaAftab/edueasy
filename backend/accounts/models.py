from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [('student','Student'), ('teacher','Teacher')]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    plan = models.CharField(max_length=10, choices=[('free','Free'),('premium','Premium')], default='free')
