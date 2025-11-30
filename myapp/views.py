from django.shortcuts import render, HttpResponse
from .models import EmailsSent

# Create your views here.

def home(request):
    return render(request, 'home.html')

def email(request):
    emails = EmailsSent.objects.all()
    return render(request, 'emailsSent.html', {'emails': emails})