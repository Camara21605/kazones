<<<<<<< HEAD
# from django.urls import path
# from . import views

# # ✅ Définir le namespace pour cette app
# app_name = "administrateur"

# urlpatterns = [
#     path('ajouter-offre/', views.liste_offres, name='ajouter_offre'),
#         # Vues pour modifier et supprimer une offre
#     path('modifier-offre/<int:offre_id>/', views.modifier_offre, name='modifier_offre'),
#     path('supprimer-offre/<int:offre_id>/', views.supprimer_offre, name='supprimer_offre'),
    
#     # Page de connexion
#     path("login/", views.login, name="login"),

#     # Inscription
#     path("register/", views.register, name="register"),

#     # Tableau de bord
#     path("tableau_de_bord/", views.tableau_de_bord, name="tableau_de_bord"),

#     # Modifier profil
#     path("modifier_profil/", views.modifier_profil, name="modifier_profil"),

#     # Mot de passe oublié
#     path("mot_de_passe_oubliez/", views.mot_de_passe_oubliez, name="mot_de_passe_oubliez"),
#     path("reinitialiser_mot_de_passe/", views.reinitialiser_mot_de_passe, name="reinitialiser_mot_de_passe"),

#     # Envoyer le message global
#     path("message_global/", views.envoyer_message_global, name="envoyer_message_global"),

#     # Envoyer message individuel
#     path('message_individuel/', views.envoyer_message_individuel, name='envoyer_message_individuel'),

#     # Déconnexion
#     path("deconnexion/", views.deconnexion, name="deconnexion"),

#     # Gestion entreprise avec super admin
#     path("ajouter_entreprise/", views.gestion_entreprises, name="ajouter_entreprise"),
#     # path('modifier_entreprise/<int:user_id>/', views.modifier_entreprise, name='modifier_entreprise'),
#     # path('supprimer_entreprise/<int:user_id>/', views.supprimer_entreprise, name='supprimer_entreprise'),
# ]


# =============================================================================
#  urls.py  —  K-OZONE Admin Dashboard
#  ──────────────────────────────────────────────────────────────────────────
#  ARCHITECTURE :
#    • Une seule URL HTML  →  / ou /admin/  →  admin_dashboard (SPA)
#    • Toutes les autres URLs sont des endpoints AJAX (POST uniquement)
#      appellés par le JavaScript du template via fetch()
#
#  COMMENT ÇA MARCHE :
#    Le template HTML (SPA) appelle ces endpoints depuis le JS ainsi :
#
#      fetch('/ajax/offres/add/', {
#        method: 'POST',
#        headers: {
#          'X-CSRFToken': document.querySelector('[name=csrf-token]').content,
#          'Content-Type': 'application/x-www-form-urlencoded',
#        },
#        body: new URLSearchParams({
#          off_title:   document.getElementById('off_title').value,
#          off_company: document.getElementById('off_company').value,
#          off_loc:     document.getElementById('off_loc').value,
#          off_type:    document.getElementById('off_type').value,
#          off_salary:  document.getElementById('off_salary').value,
#          off_deadline:document.getElementById('off_deadline').value,
#          off_desc:    document.getElementById('off_desc').value,
#        })
#      })
#      .then(r => r.json())
#      .then(data => {
#        if(data.success){
#          OFFRES.unshift(data.offre);    // Mise à jour du tableau JS
#          renderOffres();                 // Re-rendu du tableau HTML
#          showToast(data.message, 'success');
#          closeModal('modalAddOffre');
#        } else {
#          showToast(data.error, 'danger');
#        }
#      });
#
#  CSRF :
#    Le template doit contenir dans le <head> :
#      <meta name="csrf-token" content="{{ csrf_token }}">
#    Et dans le JS (en haut du script) :
#      const CSRF = document.querySelector('meta[name="csrf-token"]').content;
# =============================================================================

from django.urls import path  # Fonction de définition des routes URL
from . import views            # Import de toutes les vues du fichier views.py

# Nom de l'application (utilisé pour les reverse URLs : {% url 'admin_kozone:dashboard' %})
app_name = 'admin_kozone'

urlpatterns = [

    # ─────────────────────────────────────────────────────────────────────
    # URL PRINCIPALE — Vue HTML unique (Single Page Application)
    # Injecte toutes les données JSON dans le template.
    # Le JS navigate() gère ensuite l'affichage des sections.
    # ─────────────────────────────────────────────────────────────────────
    # Page de connexion
    path("login/", views.login, name="login"),

#     # Inscription
    path("register/", views.register, name="register"),

    path(
        '',                           # URL : /admin/  (ou / selon votre include dans urls.py principal)
        views.admin_dashboard,        # Vue : rend le template complet avec toutes les données JSON
        name='tableau_de_bord'              # Nom : {% url 'admin_kozone:dashboard' %}
    ),

    # ─────────────────────────────────────────────────────────────────────
    # OFFRES D'EMPLOI — Endpoints AJAX
    # Appelés par addOffre(), saveOffre(), delOffre() dans le JS
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/offres/add/',           # POST → Crée une offre (addOffre() dans le JS)
        views.ajax_offre_add,
        name='ajax_offre_add'
    ),
    path(
        'ajax/offres/<int:pk>/edit/', # POST → Modifie une offre (saveOffre() dans le JS)
        views.ajax_offre_edit,
        name='ajax_offre_edit'
    ),
    path(
        'ajax/offres/<int:pk>/delete/', # POST → Supprime une offre (delOffre() dans le JS)
        views.ajax_offre_delete,
        name='ajax_offre_delete'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # FORMATIONS — Endpoints AJAX
    # Appelés par addFormation(), saveFormation(), delFormation() dans le JS
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/formations/add/',
        views.ajax_formation_add,
        name='ajax_formation_add'
    ),
    path(
        'ajax/formations/<int:pk>/edit/',
        views.ajax_formation_edit,
        name='ajax_formation_edit'
    ),
    path(
        'ajax/formations/<int:pk>/delete/',
        views.ajax_formation_delete,
        name='ajax_formation_delete'
    ),



    # ─────────────────────────────────────────────────────────────────────
    # UTILISATEURS — Endpoints AJAX
    # Appelés par addUser(), saveUser(), delUser() dans le JS
    # ─────────────────────────────────────────────────────────────────────

    # path(
    #     'ajax/users/add/',
    #     views.ajax_user_add,
    #     name='ajax_user_add'
    # ),
    path(
        'ajax/users/<int:pk>/edit/',
        views.ajax_user_edit,
        name='ajax_user_edit'
    ),
    path(
        'ajax/users/<int:pk>/delete/',
        views.ajax_user_delete,
        name='ajax_user_delete'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # ENTREPRISES — Endpoints AJAX
    # Appelés par addEntreprise(), saveEntreprise(), delEntreprise() dans le JS
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/entreprises/add/',
        views.ajax_entreprise_add,
        name='ajax_entreprise_add'
    ),
    path(
        'ajax/entreprises/<int:pk>/edit/',
        views.ajax_entreprise_edit,
        name='ajax_entreprise_edit'
    ),
    path(
        'ajax/entreprises/<int:pk>/delete/',
        views.ajax_entreprise_delete,
        name='ajax_entreprise_delete'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # CANDIDATURES OFFRES — Endpoints AJAX
    # Appelés par les boutons de statut et poubelle dans renderCandOffres() du JS
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/cand-offres/<int:pk>/statut/',    # POST → Accepter / Refuser / Entretien
        views.ajax_cand_offre_statut,
        name='ajax_cand_offre_statut'
    ),
    path(
        'ajax/cand-offres/<int:pk>/delete/',    # POST → Supprimer une candidature offre
        views.ajax_cand_offre_delete,
        name='ajax_cand_offre_delete'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # CANDIDATURES FORMATIONS — Endpoints AJAX
    # Appelés par les boutons dans renderCandFormations() du JS
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/cand-formations/<int:pk>/statut/',  # POST → Confirmer / Refuser / Terminer
        views.ajax_cand_formation_statut,
        name='ajax_cand_formation_statut'
    ),
    path(
        'ajax/cand-formations/<int:pk>/delete/',  # POST → Supprimer une inscription
        views.ajax_cand_formation_delete,
        name='ajax_cand_formation_delete'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # MESSAGERIE — Endpoints AJAX
    # Appelés par openViewModal(), markUnread(), sendReply(),
    #             sendPrivate(), sendGroup(), sendMsgAdmin() dans le JS
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/messages/<int:pk>/view/',    # POST → Ouvre + marque lu (openViewModal)
        views.ajax_message_view,
        name='ajax_message_view'
    ),
    path(
        'ajax/messages/<int:pk>/unread/',  # POST → Marque non lu (markUnread)
        views.ajax_message_unread,
        name='ajax_message_unread'
    ),
    path(
        'ajax/messages/<int:pk>/delete/',  # POST → Supprime le message
        views.ajax_message_delete,
        name='ajax_message_delete'
    ),
    path(
        'ajax/messages/<int:pk>/reply/',   # POST → Réponse par email (sendReply)
        views.ajax_message_reply,
        name='ajax_message_reply'
    ),
    path(
        'ajax/messages/prive/',            # POST → Message individuel (sendPrivate / modalPrivate)
        views.ajax_message_prive,
        name='ajax_message_prive'
    ),
    path(
        'ajax/messages/groupe/',           # POST → Message de groupe (sendGroup / modalGroup / sendMsgAdmin)
        views.ajax_message_groupe,
        name='ajax_message_groupe'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # PARAMÈTRES — Endpoints AJAX
    # Appelés par les boutons "Enregistrer" des 3 cards de page-parametres
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/parametres/site/',      # POST → Infos du site (nom, email, téléphone, adresse)
        views.ajax_parametres_site,
        name='ajax_parametres_site'
    ),
    path(
        'ajax/parametres/password/',  # POST → Changement de mot de passe (section Sécurité)
        views.ajax_parametres_password,
        name='ajax_parametres_password'
    ),
    path(
        'ajax/parametres/notifs/',    # POST → Préférences notifications (checkboxes)
        views.ajax_parametres_notifs,
        name='ajax_parametres_notifs'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # PROFIL ADMIN — Endpoint AJAX
    # Appelé par saveAdminProfile() dans le JS (bouton "Sauvegarder" de modalEditAdmin)
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/profil/save/',          # POST → Sauvegarde profil admin (modalEditAdmin)
        views.ajax_profil_save,
        name='ajax_profil_save'
    ),

    # ─────────────────────────────────────────────────────────────────────
    # NOTIFICATIONS — Endpoints AJAX
    # Appelés par renderNotifications(), markAllRead(), clearNotifications() dans le JS
    # ─────────────────────────────────────────────────────────────────────

    path(
        'ajax/notifications/',            # GET → Liste des notifications (renderNotifications)
        views.ajax_notifications_list,
        name='ajax_notifications_list'
    ),
    path(
        'ajax/notifications/<int:pk>/read/',  # POST → Marque une notification lue
        views.ajax_notification_read,
        name='ajax_notification_read'
    ),
    path(
        'ajax/notifications/all-read/',   # POST → Marque toutes lues (markAllRead)
        views.ajax_notifications_all_read,
        name='ajax_notifications_all_read'
    ),
    path(
        'ajax/notifications/clear/',      # POST → Vide tout (clearNotifications)
        views.ajax_notifications_clear,
        name='ajax_notifications_clear'
=======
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
>>>>>>> developpeur
    ),
]
