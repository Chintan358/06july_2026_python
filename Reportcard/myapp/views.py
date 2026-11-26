from django.shortcuts import render,redirect
from myapp.models import *
from django.core.paginator import Paginator
from django.db.models import Sum,Count,Q
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

# Create your views here.
def index(request):
    students = Student.objects.all()
    paginator = Paginator(students, 5)  # Show 25 contacts per page.

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request,"index.html",{"students":page_obj})


def result(request):
    id = request.GET['stid']
    action = request.GET['action']
    marks = Result.objects.filter(student_id=id)
    
    
    #total and pass or faill
    sum = 0
    count=0
    for m in marks:
        sum+=m.marks
        if m.marks<18:
            count+=1

    # percentage
    pr = sum*100/350
    
    #rank
    
    # students = Student.objects.annotate(total_marks=Sum('result__marks')).order_by("-total_marks")
    
    students = Student.objects.annotate(
    failed_subjects=Count(
        'result',
        filter=Q(result__marks__lt=18)
    ),
    total_marks=Sum('result__marks')
    ).filter(
        failed_subjects=0
    ).order_by('-total_marks')
    
    rank=1
    flag=0
    for st in students:
        if st.id==int(id):
            flag=1
        if st.id==int(id):
            break
        rank+=1

    if flag==0:
        rank=None
        
       
    
    
    if action=='view':
        return render(request,"result.html",{"marks":marks,"sum":sum,"pr":round(pr,2),"flag":count,"rank":rank})
    else:
        
        subject = "Annual Exam Result"
        from_email = settings.DEFAULT_FROM_EMAIL
        to = ["chintan.tops@gmail.com"]

        # Render HTML content with dynamic context
        html_content = render_to_string('result.html', {"marks":marks,"sum":sum,"pr":round(pr,2),"flag":count,"rank":rank})
        
        # Create plain-text fallback from the HTML
        text_content = strip_tags(html_content)

        # Create and send the email
        msg = EmailMultiAlternatives(subject, text_content, from_email, to)
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        
        return redirect("index")