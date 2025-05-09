from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class CatererOwner(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15)
    address = models.TextField()
    profile_image = models.ImageField(upload_to="caterer_profiles/", blank=True, null=True)
    type = models.CharField(max_length=20, default="Caterer")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    license_number = models.CharField(max_length=50, blank=True, null=True)
    id_proof = models.FileField(upload_to='id_proofs/', blank=True)
    food_handling_certificate = models.FileField(upload_to="caterer_certs/", blank=True, null=True)
    
    def __str__(self):
        return self.user.first_name + " " + self.user.last_name

class CuisineType(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class CateringService(models.Model):
    SERVICE_TYPES = (
        ('Wedding', 'Wedding Catering'),
        ('Birthday', 'Birthday Party'),
        ('Corporate', 'Corporate Events'),
        ('Buffet', 'Buffet Service'),
        ('Plated', 'Plated Service'),
        ('Family', 'Family Gathering'),
        ('Other', 'Other')
    )
    
    owner = models.ForeignKey(CatererOwner, on_delete=models.CASCADE)
    service_name = models.CharField(max_length=100)
    description = models.TextField()
    base_price_per_person = models.DecimalField(max_digits=10, decimal_places=2)
    min_guests = models.IntegerField(default=10)
    max_guests = models.IntegerField(default=100)
    city = models.CharField(max_length=50)
    area = models.CharField(max_length=100)
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPES)
    featured_image = models.ImageField(upload_to="catering_services/")
    cuisine_types = models.ManyToManyField(CuisineType)
    vegetarian_available = models.BooleanField(default=True)
    vegan_available = models.BooleanField(default=False)
    gluten_free_available = models.BooleanField(default=False)
    setup_time_hours = models.IntegerField(default=2)
    contact_phone = models.CharField(max_length=15)
    contact_email = models.EmailField()
    service_status = models.CharField(max_length=20, default="Available")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.service_name

class CateringMenu(models.Model):
    service = models.ForeignKey(CateringService, on_delete=models.CASCADE, related_name='menus')
    menu_name = models.CharField(max_length=100)
    description = models.TextField()
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2)
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.menu_name} for {self.service.service_name}"

class MenuItem(models.Model):
    menu = models.ForeignKey(CateringMenu, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)
    
    def __str__(self):
        return self.item_name

class CateringImage(models.Model):
    service = models.ForeignKey(CateringService, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to="catering_images/")
    is_featured = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Image for {self.service.service_name}"

class CateringBooking(models.Model):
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
    service = models.ForeignKey(CateringService, on_delete=models.CASCADE)
    menu = models.ForeignKey(CateringMenu, on_delete=models.SET_NULL, null=True, blank=True)
    booking_date = models.DateField()
    event_time = models.TimeField()
    event_type = models.CharField(max_length=50)
    venue_address = models.TextField()
    number_of_guests = models.IntegerField()
    special_requirements = models.TextField(blank=True, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    booking_status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='Pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Booking for {self.service.service_name} on {self.booking_date}"