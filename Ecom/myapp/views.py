from django.shortcuts import render
from myapp.models import *
from myapp.serializer import *
from rest_framework.response import Response
from rest_framework.decorators import api_view,APIView,permission_classes
from rest_framework.permissions import IsAdminUser, IsAuthenticated,AllowAny
from rest_framework.viewsets import ModelViewSet
from django.contrib.auth.models import User


class UserViewset(ModelViewSet):
    queryset=User.objects.all()
    serializer_class=UserSerializer


class CategoryViewset(ModelViewSet):
    queryset=Category.objects.all()
    serializer_class=CategorySerializer
    

class ProductViewset(ModelViewSet):
    queryset=Product.objects.all()
    serializer_class=ProductSerializer

