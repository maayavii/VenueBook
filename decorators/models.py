from django.db import models

# Create your models here.
# models.py for decorators app

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from django.db import models
from django.contrib.auth.models import User

class DecoratorOwner(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15)
    address = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to="decorator_profiles/", blank=True, null=True)
    license_number = models.CharField(max_length=50, blank=True, null=True)
    id_proof = models.FileField(upload_to='id_proofs/',blank=True)
    food_handling_certificate = models.FileField(upload_to="caterer_certs/", blank=True, null=True)
    
    type = models.CharField(max_length=20, default="Decorator")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")  # Pending, Approved, Rejected
    
    def __str__(self):
        return self.user.first_name + " " + self.user.last_name

    # Optional: method to display the human-readable value of status
    def get_status_display(self):
        return dict(self.STATUS_CHOICES).get(self.status)

class DecorationService(models.Model):
    DECORATION_TYPES = (
        ('Wedding', 'Wedding Decoration'),
        ('Birthday', 'Birthday Decoration'),
        ('Corporate', 'Corporate Events'),
        ('Festival', 'Festival Decoration'),
        ('Other', 'Other')
    )
    
    owner = models.ForeignKey(DecoratorOwner, on_delete=models.CASCADE)
    service_name = models.CharField(max_length=100)
    description = models.TextField()
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    city = models.CharField(max_length=50)
    area = models.CharField(max_length=100)
    contact_phone = models.CharField(max_length=15, help_text="Contact number for service inquiries", null=True)
    contact_email = models.EmailField(help_text="Email address for service inquiries", null=True)

    service_type = models.CharField(max_length=20, choices=DECORATION_TYPES)
    featured_image = models.ImageField(upload_to="decoration_services/")
    capacity = models.IntegerField(help_text="Maximum venue size in sq ft")
    themes_available = models.TextField()
    materials_used = models.TextField()
    setup_time_hours = models.IntegerField(default=2)
    service_status = models.CharField(max_length=20, default="Available")  # Available, Unavailable
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.service_name

class DecorationImage(models.Model):
    service = models.ForeignKey(DecorationService, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to="decoration_images/")
    is_featured = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Image for {self.service.service_name}"

class DecorationBooking(models.Model):
    BOOKING_STATUS = (
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Cancelled', 'Cancelled'),
        ('Completed', 'Completed')
    )
    
    PAYMENT_STATUS = (
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Refunded', 'Refunded')
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service = models.ForeignKey(DecorationService, on_delete=models.CASCADE)
    booking_date = models.DateField()
    event_time = models.TimeField()
    event_type = models.CharField(max_length=50)
    venue_address = models.TextField()
    venue_size = models.IntegerField(help_text="Size in sq ft")
    additional_requirements = models.TextField(blank=True, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    booking_status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='Pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Booking for {self.service.service_name} on {self.booking_date}"