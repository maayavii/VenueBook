from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class VenueOwner(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15, null=True)
    type = models.CharField(max_length=15, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    license_number = models.CharField(max_length=50, blank=True, null=True)
    id_proof = models.FileField(upload_to='id_proofs/',blank=True)
    food_handling_certificate = models.FileField(upload_to="caterer_certs/", blank=True, null=True)
    
    def __str__(self):
        return self.user.username

class Venue(models.Model):
    owner = models.ForeignKey(VenueOwner, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    address = models.CharField(max_length=300)
    contact = models.CharField(max_length=20)
    price_per_hour = models.IntegerField()
    price_per_day = models.IntegerField(default=0)  # New field

    venue_type = models.CharField(max_length=50, null=True)
    capacity = models.IntegerField(null=True)
    image = models.FileField(upload_to="media", null=True)
    city = models.CharField(max_length=200, null=True)
    amenities = models.TextField(null=True)
    desc = models.TextField()
    venue_status = models.CharField(max_length=50, null=True)

    # 🔽 Add this method here
    def save(self, *args, **kwargs):
        self.price_per_day = self.price_per_hour * 8  # assuming 8 hours/day
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Booking(models.Model):
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    booking_date = models.DateField()
    start_time = models.TimeField(null=True)
    end_time = models.TimeField(null=True)
    event_type = models.CharField(max_length=100, null=True)
    expected_guests = models.IntegerField(null=True)
    additional_requirements = models.TextField(null=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    booking_status = models.CharField(max_length=20, default="Pending")
    payment_status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)
   
    def __str__(self):
        return f"{self.venue.name} - {self.booking_date} - {self.user.username}"