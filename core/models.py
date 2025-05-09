from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    subject = models.CharField(max_length=50)
    message = models.TextField()
   
    def __str__(self):
        return self.name

class VenueImage(models.Model):
    venue = models.ForeignKey('owners.Venue', on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='venue_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.venue.name}"