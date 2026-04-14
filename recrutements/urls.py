from django.urls import path

from . import views

urlpatterns = [
    path("ajouter-offre/", views.ajouter_demande, name="ajouter_demande"),
    path("", views.liste_job, name="job"),
    path("<int:job_id>/offre", views.detail_job, name="detail_job"),
    path("<int:job_id>/postuler/", views.postuler_job, name="postuler_job"),
    path("<int:job_id>/retour/", views.retour_job, name="retour_job"),
]
