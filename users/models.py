from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class UserModel(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15, null=True)
    type = models.CharField(max_length=15, null=True)
    status = models.CharField(max_length=20, null=True)
   
    def __str__(self):
        return self.user.username