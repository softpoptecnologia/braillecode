from django.urls import path

from . import views

app_name = 'commercial'

urlpatterns = [
    path('', views.contact_page, name='contact'),
    path('sucesso/<str:protocol>/', views.contact_success, name='contact_success'),
]
