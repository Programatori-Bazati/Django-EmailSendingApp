from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('email_sender/', views.email_sender, name='email_sender'),
    path('api/create-temp-email/', views.CreateTempEmailView.as_view(), name='create_temp_email'),
    path('api/send-email/', views.SendEmailView.as_view(), name='send_email'),
    path('api/emails/', views.EmailListView.as_view(), name='email_list'),
]
