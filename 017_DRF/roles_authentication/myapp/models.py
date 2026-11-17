from django.db import models
from django.contrib.auth.models import AbstractUser
from myapp.manager import *

class Roles(models.Model):
    name= models.CharField(max_length=20)

class CustomeUser(AbstractUser):
    role = models.ForeignKey(Roles,on_delete=models.CASCADE,null=True)
    phone = models.CharField(max_length=20,unique=True)
    
    username=None
    
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []
    
    objects = UserManager()