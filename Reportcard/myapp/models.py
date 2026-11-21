from django.db import models

class Dept(models.Model):
    name  = models.CharField(max_length=20)
    
class Enrollment(models.Model):
    number = models.CharField(max_length=10)
    
class Student(models.Model):
    dept = models.ForeignKey(Dept, on_delete=models.CASCADE)
    enno = models.OneToOneField(Enrollment, on_delete=models.CASCADE)
    name = models.CharField(max_length=20)
    email = models.CharField(max_length=50)
    age = models.IntegerField()
    
class Subject(models.Model):
    name = models.CharField(max_length=20)
    
class Result(models.Model):
    student = models.ForeignKey(Student,on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject,on_delete=models.CASCADE)
    marks = models.IntegerField()