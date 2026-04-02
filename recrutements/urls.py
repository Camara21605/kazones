# administrateur/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('ajouter-demande/', views.ajouter_demande, name='ajouter_demande'),
    # autres routes...
]
