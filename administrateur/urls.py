from django.urls import path
from . import views

urlpatterns = [
    # Page de connexion
    path("login/", views.login, name="login"),

    # # Inscription
    path("register/", views.register, name="register"),

     # Tableau de bord
    path("tableau_de_bord/", views.tableau_de_bord, name="tableau_de_bord"),

    # Modifier profil
    path("modifier_profil/", views.modifier_profil, name="modifier_profil"),

    #Mot de passe oubliez 
    path("mot_de_passe_oubliez/", views.mot_de_passe_oubliez, name="mot_de_passe_oubliez"),

     #Mot de passe oubliez 
    path("reinitialiser_mot_de_passe/", views.reinitialiser_mot_de_passe, name="reinitialiser_mot_de_passe"),

    # envoyer le message global
    path("message_global/", views.envoyer_message_global, name="envoyer_message_global"),

    #envois message individiel 

    path('message_individuel/', views.envoyer_message_individuel, name='envoyer_message_individuel'),




    # Déconnexion
    path("deconnexion/", views.deconnexion, name="deconnexion"),




    # LA GESTION D'ENTREPRISE AVEC LE SUPER ADMIN
    path("ajouter_entreprise/",views.gestion_entreprises, name="ajouter_entreprise"),
    # path('modifier_entreprise/<int:user_id>/', views.modifier_entreprise, name='modifier_entreprise'),
    # path('supprimer_entreprise/<int:user_id>/', views.supprimer_entreprise, name='supprimer_entreprise'),
]