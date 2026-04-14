from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.login, name="login"),
    path("register/", views.register, name="register"),
    path("tableau_de_bord/", views.tableau_de_bord, name="tableau_de_bord"),
    path("modifier_profil/", views.modifier_profil, name="modifier_profil"),
    path("mot_de_passe_oubliez/", views.mot_de_passe_oubliez, name="mot_de_passe_oubliez"),
    path(
        "reinitialiser_mot_de_passe/",
        views.reinitialiser_mot_de_passe,
        name="reinitialiser_mot_de_passe",
    ),
    path("message_global/", views.envoyer_message_global, name="envoyer_message_global"),
    path("message_individuel/", views.envoyer_message_individuel, name="envoyer_message_individuel"),
    path("deconnexion/", views.deconnexion, name="deconnexion"),
    path("ajouter_entreprise/", views.gestion_entreprises, name="ajouter_entreprise"),
    path(
        "modifier_entreprise/<int:user_id>/",
        views.modifier_entreprise,
        name="modifier_entreprise",
    ),
    path(
        "supprimer_entreprise/<int:user_id>/",
        views.supprimer_entreprise,
        name="supprimer_entreprise",
    ),
    path("contact/", views.contact_page, name="contact"),
    path("new_contact/", views.traiter_contact, name="new_contact"),
    path(
        "newsletter/subscribe/",
        views.newsletter_subscribe,
        name="newsletter_subscribe",
    ),
]
