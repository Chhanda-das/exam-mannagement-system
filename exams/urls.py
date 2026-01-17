from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.student_dashboard, name='home'),
    path('register/', views.register, name='register'),

    # Auth (using Django built-in)
    path('login/', auth_views.LoginView.as_view(template_name='exams/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # Exam views
    path('take_exam/<int:exam_id>/', views.take_exam, name='take_exam'),
    path('results/', views.view_results, name='view_results'),
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('cancel_exam/', views.cancel_exam, name='cancel_exam'),
]
