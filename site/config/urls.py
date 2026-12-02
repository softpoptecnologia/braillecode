from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
    path('admin/', admin.site.urls),
    path('painel/', include('apps.painel.urls')),
    path('', include('apps.core.urls')),
    path('kits/', include('apps.catalog.urls')),
    path('academy/', include('apps.academy.urls')),
    path('contato/', include('apps.commercial.urls')),
]

# Em hosting compartilhado (LiteSpeed/Passenger), servir media/static via Django
# quando o Alias do servidor não está disponível. WhiteNoise cobre /static/ em produção.
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
if settings.DEBUG:
    urlpatterns += [
        re_path(r'^static/(?P<path>.*)$', serve, {'document_root': settings.STATIC_ROOT}),
    ]
