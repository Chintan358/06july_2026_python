from faker import Faker
f = Faker()
import random
from myapp.models import *


def generate(n=50):
    depts = Dept.objects.all()
    for i in range(n):
        name = f.name()
        email = f.email()
        age = random.randint(20,30)
        dept = depts[random.randint(0,len(depts)-1)]
        enno =  Enrollment.objects.create(number=f"STD_random.randint(100,999)")
        
        Student.objects.create(name=name,email=email,age=age,dept=dept,enno=enno)
        
    print("created")
    
    
def edit():
    enroll = Enrollment.objects.all()
    for e in enroll:
        e.number=f"STD_{random.randint(100,999)}"
        e.save()
        print("done")
        
def result():
    students = Student.objects.all()
    subjects = Subject.objects.all()
    for st in students:
        for sub in subjects:
            Result.objects.create(student=st,subject=sub,marks=random.randint(0,50))