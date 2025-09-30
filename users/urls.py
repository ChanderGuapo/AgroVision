from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('registro/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('load-municipalities/', views.load_municipalities, name='load_municipalities'),
    path('perfil/', views.profile_update, name='profile_update'),
]