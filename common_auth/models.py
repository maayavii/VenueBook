from django.db import models

# Create your models here.
# common_auth/models.py

from django.db import models
from django.contrib.auth.models import User

class UserTypeManager(models.Manager):
    """
    Custom manager to handle user type relationships across the system
    """
    def get_user_type(self, user):
        """
        Determines the type of a user by checking all model types
        """
        from users.models import UserModel
        from owners.models import VenueOwner
        from Catering.models import CatererOwner
        from decorators.models import DecoratorOwner
        
        if UserModel.objects.filter(user=user).exists():
            return 'user', UserModel.objects.get(user=user)
        elif VenueOwner.objects.filter(user=user).exists():
            return 'venue_owner', VenueOwner.objects.get(user=user)
        elif CatererOwner.objects.filter(user=user).exists():
            return 'caterer', CatererOwner.objects.get(user=user)
        elif DecoratorOwner.objects.filter(user=user).exists():
            return 'decorator', DecoratorOwner.objects.get(user=user)
        return None, None

class AuthenticationLog(models.Model):
    """
    Track authentication attempts for security and analytics
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    username_attempted = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    success = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.username_attempted} - {'Success' if self.success else 'Failed'}"

class RegistrationOTP(models.Model):
    """
    For email verification or mobile verification if needed
    """
    email = models.EmailField(unique=True)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.email} - {'Verified' if self.verified else 'Not Verified'}"

class UserSession(models.Model):
    """
    Track user sessions for activity monitoring
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=40)
    last_activity = models.DateTimeField(auto_now=True)
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.login_time}"

# common_auth/models.py

# common_auth/models.py (Add this to your existing models.py)

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid
from datetime import timedelta

class UserVerification(models.Model):
    """Model for storing email verification tokens"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    verification_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    token_created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Verification for {self.user.username}"
    
    def is_valid(self):
        """Check if the verification token is still valid (within 24 hours)"""
        return timezone.now() <= self.token_created_at + timedelta(hours=24)


class PasswordResetToken(models.Model):
    """Model for storing password reset tokens"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Password reset for {self.user.username}"
    
    def is_valid(self):
        """Check if the password reset token is still valid (within 24 hours)"""
        return timezone.now() <= self.created_at + timedelta(hours=24) and not self.is_used



class AuthenticationLog(models.Model):
    """Model for logging authentication attempts"""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    username_attempted = models.CharField(max_length=150)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True,null=True)
    success = models.BooleanField(default=False)
    action = models.CharField(max_length=50, default='login', 
                             choices=[('login', 'Login'), 
                                      ('logout', 'Logout'),
                                      ('password_reset', 'Password Reset')])
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.username_attempted} - {'Success' if self.success else 'Failed'} - {self.timestamp}"


class UserSession(models.Model):
    """Model for tracking user sessions"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=40)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True,null=True)
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-login_time']
    
    def __str__(self):
        return f"{self.user.username} - {self.login_time}"