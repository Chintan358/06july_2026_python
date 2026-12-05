from django.shortcuts import render,redirect
from myapp.models import *
from myapp.forms import *


def index(request):
    if request.method=='POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("index")
    form = StudentForm()
    return render(request,"index.html",{"form":form})