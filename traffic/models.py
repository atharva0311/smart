from django.db import models
from django.contrib.auth.models import User

class Intersection(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return self.name

class AccidentEvent(models.Model):
    intersection = models.ForeignKey(Intersection, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    confidence = models.FloatField(default=0.0)
    screenshot = models.ImageField(upload_to='screenshots/', blank=True, null=True)
    status = models.CharField(max_length=20, default='pending')  # pending, verified, false
    verified_real = models.BooleanField(default=False)
    action_taken = models.CharField(max_length=20, default='none')  # controller, hospital
    
    def __str__(self):
        return f"Accident at {self.intersection.name} - {self.status}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True)
