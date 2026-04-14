from django.urls import path

from . import views

urlpatterns = [
    path("", views.formations, name="formations"),
    path("<slug:slug>/detail_formation", views.detail_formation, name="detail_formation"),
    path("<slug:slug>/inscription/", views.inscription_formation, name="inscription_formation"),
    path("<slug:slug>/retour/", views.retour_formation, name="retour_formation"),
]
