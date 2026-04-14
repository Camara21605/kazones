

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
<<<<<<< HEAD
 
    path('', include('administrateur.urls')),  # ou ton app principale
    # path("",include("recrutements.urls")),
=======
>>>>>>> developpeur
    path('admin/', admin.site.urls),
    path("", include('administrateur.urls')),
    path("recrutement/", include("recrutements.urls")),
    path("formation/", include("formations.urls")),
    path("", include("routes.web.navbar_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
