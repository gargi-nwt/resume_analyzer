from django.urls import path
from analyzer import views


urlpatterns = [
    path('', views.upload_resume, name='home'),  
    path('upload/', views.upload_resume, name='upload_resume'),
    path('dashboard/', views.analysis_dashboard, name='dashboard'),
    path('resume/<int:resume_id>/', views.resume_detail, name='resume_detail'),
]

