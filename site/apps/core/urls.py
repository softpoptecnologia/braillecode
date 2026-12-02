from django.urls import path

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('idioma/<str:lang_code>/', views.set_language, name='set_language'),
    path('como-funciona/', views.how_it_works, name='how_it_works'),
    path('jornada-de-aprendizagem/', views.learning_journey, name='learning_journey'),
    path('bncc-computacao/', views.bncc_page, name='bncc'),
    path('computacao-desplugada/', views.unplugged_page, name='unplugged'),
    path('educacao-inclusiva/', views.inclusion_page, name='inclusion'),
    path('para-educadores/', views.educators_page, name='educators'),
    path('para-escolas-e-governos/', views.institutions_page, name='institutions'),
    path('ciencia-e-inovacao/', views.science_page, name='science'),
    path('quem-somos/', views.about_page, name='about'),
    path('privacidade/', views.privacy_page, name='privacy'),
    path('demonstracoes/', views.demos_page, name='demos'),
    path('aplicativo/', views.app_page, name='app'),
]
