from django.urls import *
from myapp.views import *
from rest_framework.routers import DefaultRouter
router =DefaultRouter()

router.register("users",UserViewSet,basename="user")
urlpatterns = [
    
    path("",include(router.urls)),
    path("students",student_api),
    path("faculties",faculty_api)
]
