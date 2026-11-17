from django.shortcuts import render
from rest_framework.response import Response
from myapp.serializer import *
from myapp.models import *
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import api_view,permission_classes
from myapp.permission import *



class UserViewSet(ModelViewSet):
    queryset=CustomeUser.objects.all()
    serializer_class=UserSerailizer


@api_view(['GET'])
@permission_classes([IsStudent])
def student_api(request):
    return Response("student api calling")

@api_view(['GET'])
@permission_classes([IsFaculty])
def faculty_api(request):
    return Response("faculty api calling")