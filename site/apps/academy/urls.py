from django.urls import path

from . import views

app_name = 'academy'

urlpatterns = [
    path('', views.academy_home, name='home'),
    path('atividade/<slug:slug>/', views.activity_detail, name='activity_detail'),
]
