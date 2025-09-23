from django.urls import path
from analyzer import views


urlpatterns = [
    path('', views.upload_resume, name='home'),  
    path('upload/', views.upload_resume, name='upload_resume'),
]

