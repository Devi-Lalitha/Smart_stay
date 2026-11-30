from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings


class User(AbstractUser):
    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("student", "Student"),
    )
    role = models.CharField(max_length=20, choices=[
    ('admin', 'Admin'),
    ('student', 'Student')]
)



class RoomAllocation(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    room_number = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.student.username} - Room {self.roomNumber}"



class MessConfirmation(models.Model):
    username = models.CharField(max_length=100)
    confirmed_at = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return self.username


class Maintenance(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    room_number = models.CharField(max_length=20)
    problem = models.TextField()
    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True) 
    def __str__(self):
        return self.room_number


class MessAttendance(models.Model):
    username = models.CharField(max_length=100, unique=True)
    date = models.DateField(auto_now_add=True)
    confirmed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username


class GatePass(models.Model):
    STATUS_CHOICES = [
        ("Requested", "Requested"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE)
    reason = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Requested")

    def __str__(self):
        return f"{self.student.username} - {self.status}"