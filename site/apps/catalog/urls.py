from django.urls import path

from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.kit_list, name='kit_list'),
    path('<slug:slug>/', views.kit_detail, name='kit_detail'),
]
