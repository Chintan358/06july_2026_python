from django.urls import path,include
from myapp.views import *
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter

router =DefaultRouter()
router.register("users",UserViewset,basename='user')
router.register("categories",CategoryViewset,basename='category')
router.register("products",ProductViewset,basename='product')

urlpatterns = [
    path("",include(router.urls))
]+static(settings.MEDIA_URL,document_root = settings.MEDIA_ROOT)