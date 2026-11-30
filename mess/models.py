from django.db import models
from backend.models import User


class MessRSVP(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    will_eat = models.BooleanField(default=True)
