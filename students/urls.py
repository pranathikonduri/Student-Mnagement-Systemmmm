from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import LoginForm
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path(
        'login/',
        LoginView.as_view(
            authentication_form=LoginForm,
            template_name='registration/login.html',
        ),
        name='login',
    ),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('students/add/', views.student_create, name='student_create'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    path('students/<int:pk>/edit/', views.student_update, name='student_update'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
]
