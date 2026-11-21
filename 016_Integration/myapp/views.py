from django.shortcuts import render
import razorpay
from django.http import HttpResponse,JsonResponse
from django.core.mail import send_mail
from django.http import HttpResponse
from django.conf import settings
from django.core.mail import EmailMultiAlternatives


 
 
# Create your views here.
def index(request):
    return render(request,"index.html")

def payment(request):
   
    amt = int(request.GET['amt'])
    client = razorpay.Client(auth=("rzp_test_TnM3wp19lgI5Tn", "lql1IJBPqnSYvEXPBFLWhGGe"))

    data = { "amount": amt*100, "currency": "INR", "receipt": "order_rcptid_11" }
    payment = client.order.create(data=data)
    # Amount is in currency subunits.
    return JsonResponse(payment)


def send_simple_email(request):
    send_mail(
        subject='Hello from Django',
        message='This is a simple text email sent using Django.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=['chintan.tops@gmail.com'],
        fail_silently=False,
    )

    return HttpResponse("Email sent successfully!")


def send_html_email(request):
    subject = "Welcome to Django"

    message = "This is the plain text version of the email."

    html_message = """
    <html>
    <body style="font-family: Arial; background-color: #f4f4f4; padding: 20px;">
        <div style="background: white; padding: 20px; border-radius: 10px;">
            <h1 style="color: #2563eb;">Hello!</h1>
            <p>This is an <b>HTML email</b> sent using Django.</p>
            <p style="color: green;">HTML email successfully delivered!</p>

            <a href="https://www.djangoproject.com/"
               style="background: #2563eb; color: white; padding: 10px 15px;
               text-decoration: none; border-radius: 5px;">
                Visit Django
            </a>
        </div>
    </body>
    </html>
    """

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=["chintan.tops@gmail.com"],
        html_message=html_message,
        fail_silently=False,
    )

    return HttpResponse("HTML email sent successfully!")




def send_html_email_attachment(request):

    subject = "Welcome Email"

    text_content = "Hello! Please find your document attached."

    html_content = """
    <h2 style="color: blue;">Hello!</h2>
    <p>Your document is attached to this email.</p>
    <b>Thank you!</b>
    """

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=["chintan.tops@gmail.com"],
    )

    email.attach_alternative(html_content, "text/html")

    # Attach PDF
    with open("a.jpg", "rb") as file:
        email.attach("a.jpg.pdf", file.read(), "application/pdf")

    email.send()

    return HttpResponse("HTML email with attachment sent!")

import requests
def send_sms(request):
    
    url = "https://www.fast2sms.com/dev/bulkV2?route=q&message=hello&numbers=8347906205"

    headers = {
        "accept": "application/json",
        "Authorization":"WXfAe5cjnlMG0thTkdLD9IsgRyZbS7w41UzP3H8mKiqQNVEova9vDJtywEXpMNoUieOfPlq1r8HhdnTL"
    }

    response = requests.get(url, headers=headers)

    print(response.text)
    
    return HttpResponse(response.text)