from django.urls import path

from apps.painel import views

app_name = 'painel'

urlpatterns = [
    path('login/', views.PainelLoginView.as_view(), name='login'),
    path('logout/', views.PainelLogoutView.as_view(), name='logout'),
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('guia/', views.GuideView.as_view(), name='guide'),
    path('configuracoes/', views.SiteSettingsShortcutView.as_view(), name='settings'),
    path(
        '<str:app_label>/<str:model_name>/',
        views.ResourceListView.as_view(),
        name='list',
    ),
    path(
        '<str:app_label>/<str:model_name>/novo/',
        views.ResourceFormView.as_view(),
        name='create',
    ),
    path(
        '<str:app_label>/<str:model_name>/<int:pk>/',
        views.ResourceFormView.as_view(),
        name='edit',
    ),
    path(
        '<str:app_label>/<str:model_name>/<int:pk>/excluir/',
        views.ResourceDeleteView.as_view(),
        name='delete',
    ),
]
