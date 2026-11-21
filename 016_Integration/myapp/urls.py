from django.urls import path
from myapp.views import *


urlpatterns = [
    path('',index,name="index"),
    
    path("payment",payment, name="payment"),
    path("send-email",send_simple_email),
    path("send-html-email",send_html_email),
    path("send-attach-email",send_html_email_attachment),
    path("send-sms",send_sms)
]