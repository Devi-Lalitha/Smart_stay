from django.db import models
from backend.models import User

class GatePass(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    in_time = models.DateTimeField(null=True, blank=True)
    out_time = models.DateTimeField(null=True, blank=True)
