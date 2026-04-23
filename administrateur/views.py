
# =============================================================================
#  views.py  —  K-OZONE Admin Dashboard
#  ──────────────────────────────────────────────────────────────────────────
#  ARCHITECTURE :
#    • Zéro forms.py  →  toute validation se fait champ par champ ici
#    • Le JS du template reste INCHANGÉ : les données JS sont initialisées
#      via des variables {% ... %} injectées dans le template par Django.
#    • Chaque action CRUD est une vue AJAX (JsonResponse) car le JS du
#      template manipule des tableaux en mémoire et s'attend à des réponses
#      JSON {success, data, errors}.
#    • La navigation entre pages est gérée par navigate() en JS (SPA-style),
#      donc il n'y a qu'UNE seule vue HTML principale : admin_dashboard().
#    • Les vues AJAX correspondent exactement aux fonctions JS :
#        addOffre()        → /ajax/offres/add/
#        saveOffre()       → /ajax/offres/<id>/edit/
#        delOffre()        → /ajax/offres/<id>/delete/
#        addFormation()    → /ajax/formations/add/
#        saveFormation()   → /ajax/formations/<id>/edit/
#        delFormation()    → /ajax/formations/<id>/delete/
#        addActu()         → /ajax/actus/add/
#        saveActu()        → /ajax/actus/<id>/edit/
#        delActu() (actu)  → /ajax/actus/<id>/delete/
#        addUser()         → /ajax/users/add/
#        saveUser()        → /ajax/users/<id>/edit/
#        delUser()         → /ajax/users/<id>/delete/
#        addEntreprise()   → /ajax/entreprises/add/
#        saveEntreprise()  → /ajax/entreprises/<id>/edit/
#        delEntreprise()   → /ajax/entreprises/<id>/delete/
#        candOffre statut  → /ajax/cand-offres/<id>/statut/
#        candForm  statut  → /ajax/cand-formations/<id>/statut/
#        sendReply()       → /ajax/messages/<id>/reply/
#        markUnread()      → /ajax/messages/<id>/unread/
#        delete message    → /ajax/messages/<id>/delete/
#        sendPrivate()     → /ajax/messages/prive/
#        sendGroup()       → /ajax/messages/groupe/
#        sendMsgAdmin()    → /ajax/messages/admin-send/
#        saveAdminProfile()→ /ajax/profil/save/
#        parametres site   → /ajax/parametres/site/
#        parametres pwd    → /ajax/parametres/password/
#        parametres notifs → /ajax/parametres/notifs/
#        notifications     → /ajax/notifications/
#        notif mark read   → /ajax/notifications/<id>/read/
#        notif mark all    → /ajax/notifications/all-read/
#        notif clear       → /ajax/notifications/clear/
# =============================================================================

import json                                                 # Pour parser le body JSON des requêtes AJAX
from django.shortcuts import render, get_object_or_404      # render → rendu HTML | get_object_or_404 → récupère objet ou 404
from django.http import JsonResponse                        # Retourne du JSON au JavaScript du template
from django.views.decorators.http import require_POST       # Bloque les requêtes non-POST (sécurité)
from django.views.decorators.csrf import csrf_exempt        # À utiliser UNIQUEMENT si le JS envoie sans CSRF token (à éviter en prod)
from django.contrib.auth.decorators import login_required, user_passes_test  # Protection des vues
from django.contrib.auth import update_session_auth_hash    # Maintient la session après changement de mot de passe
from django.contrib import messages as flash                # Messages flash Django pour les redirections
from django.core.mail import send_mail                      # Envoi d'emails réels via SMTP
from django.conf import settings                            # Accès aux paramètres du projet (EMAIL_HOST, etc.)
from django.utils import timezone                           # Dates/heures avec gestion du fuseau horaire
from django.db.models import Q                              # Filtres OR dans les QuerySets
from django.core.paginator import Paginator                 # Pagination (utilisée pour les données initiales)
import re
from django.utils.text import slugify

from .models import (
    User,
    Message,                # Messages reçus   (nome, email, subject, body, date, read, attachment_name, attachment_url)
    Notification,           # Notifications    (text, icon, type, time_display, read, created_at)
    ParametresSite,         # Paramètres       (site_name, contact_email, phone, adresse, notif_messages, notif_inscriptions, notif_securite, notif_rapports)
)
from formations.models import Formation, CategorieFormation, InscriptionFormation, ProgrammeFormation
from recrutements.models import Offre, Candidature, Entreprise
# Importer toutes les vues auth séparées si besoin
from administrateur.views_auth.views_login import *
from administrateur.views_auth.views_register import *
from administrateur.views_auth.views_gesion_user import *
from administrateur.views_auth.views_mot_de_passe_oubliez import *
from administrateur.views_auth.views_reinitialiser_mot_de_passe import *
from administrateur.views_auth.views_gestion_message import *
from administrateur.views_auth.views_gestion_entreprise import *
from administrateur.views_auth.views_gestion_offre import *

from administrateur.views_auth.views_gestion_formation import *
from administrateur.views_auth.views_gestion_cand_formation import *
from administrateur.views_auth.views_gestion_cand_offre import *
from administrateur.views_auth.views_gestion_notification import *
from administrateur.views_auth.views_gestion_parametre import *
from administrateur.views_auth.views_gestion_offre import *
from administrateur.views_auth.views_contact import *


# =============================================================================
# VUE PRINCIPALE — UNE SEULE PAGE HTML (SPA)
# Le JS navigate() gère l'affichage des sections, donc Django ne rend
# qu'un seul template. Les données initiales sont injectées en JSON
# dans des variables JS via le template Django.
# =============================================================================

@admin_required
def admin_dashboard(request):

    # ── Offres ────────────────────────────────────────────────────────────
    offres_qs    = Offre.objects.all().order_by('-date_creation')
    offres_json  = json.dumps([serialize_offre(o) for o in offres_qs], ensure_ascii=False)

    # ── Formations ────────────────────────────────────────────────────────
    formations_qs   = Formation.objects.all().order_by('-id')
    formations_json = json.dumps([serialize_formation(f) for f in formations_qs], ensure_ascii=False)

    # ── Utilisateurs ──────────────────────────────────────────────────────
    users_qs   = User.objects.all().order_by('-date_creation')
    users_json = json.dumps([serialize_user(u) for u in users_qs], ensure_ascii=False)

    # ── Entreprises ───────────────────────────────────────────────────────
    entreprises_qs   = Entreprise.objects.all().order_by('-date')
    entreprises_json = json.dumps([serialize_entreprise(e) for e in entreprises_qs], ensure_ascii=False)

    # ── Candidatures offres ───────────────────────────────────────────────
    cand_offres_qs   = Candidature.objects.all().order_by('-date_candidature')
    cand_offres_json = json.dumps([serialize_cand_offre(c) for c in cand_offres_qs], ensure_ascii=False)

    # ── Candidatures formations ───────────────────────────────────────────
    cand_formations_qs   = InscriptionFormation.objects.all().order_by('-date_inscription')
    cand_formations_json = json.dumps([serialize_cand_formation(c) for c in cand_formations_qs], ensure_ascii=False)

    # ── Messages ──────────────────────────────────────────────────────────
    messages_qs   = Message.objects.all().order_by('-date')
    messages_json = json.dumps([serialize_message(m) for m in messages_qs], ensure_ascii=False)  # ✅ ensure_ascii ajouté

    # ── Notifications ─────────────────────────────────────────────────────
    notifications_qs   = Notification.objects.all().order_by('-created_at')[:50]
    notifications_json = json.dumps([serialize_notification(n) for n in notifications_qs], ensure_ascii=False)

    # ── Stats dashboard ───────────────────────────────────────────────────
    stats = {
        'total_users':        User.objects.count(),
        'total_offres_actives': Offre.objects.filter(status='active').count(),
        'total_formations':   Formation.objects.count(),
        'total_messages':     Message.objects.count(),
        'messages_non_lus':   Message.objects.filter(read=False).count(),
        'total_candidatures': Candidature.objects.count() + InscriptionFormation.objects.count(),
        'offres_pourvues':    Offre.objects.filter(status='closed').count(),
        'total_offres':       Offre.objects.count(),
        'formations_completes': 0,  # ✅ mis à 0 en attendant que tu ajoutes le champ "completed" au modèle Formation
    }

    notif_non_lues = Notification.objects.filter(read=False).count()

    # ── Admin connecté ────────────────────────────────────────────────────
    admin_info = {
        'fname':    request.user.prenom    or 'Admin',
        'lname':    request.user.nom       or 'K-OZONE',
        'email':    request.user.email     or 'admin@k-ozone.com',
        'phone':    request.user.telephone or '+224 620 000 000',
        'initials': (
            (request.user.prenom[:1] + request.user.nom[:1]).upper()
            if request.user.prenom else 'AD'
        ),
    }

    # ── Paramètres ────────────────────────────────────────────────────────
    parametres, _ = ParametresSite.objects.get_or_create(pk=1)

    context = {
        'offres_json':           offres_json,
        'formations_json':       formations_json,
        'users_json':            users_json,
        'entreprises_json':      entreprises_json,
        'cand_offres_json':      cand_offres_json,
        'cand_formations_json':  cand_formations_json,
        'messages_json':         messages_json,
        'notifications_json':    notifications_json,
        'stats':                 stats,
        'notif_non_lues':        notif_non_lues,
        'admin_info':            admin_info,
        'parametres':            parametres,
        'entreprises':           Entreprise.objects.filter(status='verified').order_by('name'),
    }

    return render(request, 'administrateur/administrateur.html', context)

# =============================================================================
# SECTION 10 — PROFIL ADMINISTRATEUR (modalEditAdmin)
# Correspond à saveAdminProfile() dans le JS du template
# =============================================================================

@admin_required
@require_POST
def ajax_profil_save(request):
    """
    Sauvegarde les modifications du profil de l'administrateur.
    Appelé par saveAdminProfile() dans le JS quand l'admin clique sur "Sauvegarder" dans modalEditAdmin.

    Champs POST (ids HTML du modal modalEditAdmin) :
      admin_fname       → Prénom           (id="admin_fname", required)
      admin_lname       → Nom              (id="admin_lname")
      admin_email       → Email            (id="admin_email", required)
      admin_phone       → Téléphone        (id="admin_phone")
      admin_old_pwd     → Mot de passe actuel  (id="admin_old_pwd", optionnel)
      admin_new_pwd     → Nouveau mot de passe (id="admin_new_pwd", optionnel)
      admin_confirm_pwd → Confirmation         (id="admin_confirm_pwd", optionnel)

    Retourne aussi les nouvelles initiales et le nom complet pour que le JS
    puisse mettre à jour l'avatar et le nom dans la topbar/sidebar :
      document.querySelectorAll('.avatar-btn').forEach(el => el.textContent = initials)
      document.querySelectorAll('.user-info .name').forEach(el => el.textContent = fullName)
    """

    fname   = request.POST.get('admin_fname', '').strip()       # id="admin_fname" — Prénom (obligatoire)
    lname   = request.POST.get('admin_lname', '').strip()       # id="admin_lname" — Nom
    email   = request.POST.get('admin_email', '').strip()       # id="admin_email" — Email (obligatoire)
    phone   = request.POST.get('admin_phone', '').strip()       # id="admin_phone" — Téléphone

    # Champs optionnels de changement de mot de passe
    old_pwd     = request.POST.get('admin_old_pwd', '').strip()      # id="admin_old_pwd"
    new_pwd     = request.POST.get('admin_new_pwd', '').strip()      # id="admin_new_pwd"
    confirm_pwd = request.POST.get('admin_confirm_pwd', '').strip()  # id="admin_confirm_pwd"

    # ── Validation des champs obligatoires ────────────────────────────────
    if not fname:
        # Identique à : if(!fname||!email){ showToast('Prénom et email requis','danger') }
        return json_error('Le prénom est requis.')

    if not email:
        return json_error('L\'email est requis.')

    if '@' not in email:
        return json_error('L\'adresse email est invalide.')

    # ── Changement de mot de passe (si les champs sont remplis) ───────────
    if old_pwd or new_pwd:

        if not old_pwd:
            # Identique à : if(!oldPwd){ showToast('Veuillez saisir votre mot de passe actuel','danger') }
            return json_error('Veuillez saisir votre mot de passe actuel.')

        if not request.user.check_password(old_pwd):
            return json_error('Le mot de passe actuel est incorrect.')

        if len(new_pwd) < 6:
            # Identique à : if(newPwd.length<6){ showToast('...au moins 6 caractères...','danger') }
            return json_error('Le nouveau mot de passe doit faire au moins 6 caractères.')

        if new_pwd != confirm_pwd:
            # Identique à : if(newPwd!==confirmPwd){ showToast('Les mots de passe ne correspondent pas','danger') }
            return json_error('Les mots de passe ne correspondent pas.')

        request.user.set_password(new_pwd)   # Change le mot de passe
        update_session_auth_hash(request, request.user)  # Maintient la session

    # ── Mise à jour des informations du profil ─────────────────────────────
    request.user.prenom = fname   # Prénom de l'admin
    request.user.nom  = lname   # Nom de l'admin
    request.user.email      = email   # Email de l'admin

    # Sauvegarde du téléphone si le modèle User a ce champ custom
    
    request.user.telephone = phone

    request.user.save()  # Persistance en base

    # ── Calcul des initiales pour le JS ───────────────────────────────────
    # Le JS fait : const initials = (fname[0]+(lname[0]||'')).toUpperCase()
    initials  = (fname[:1] + lname[:1]).upper() if fname else 'AD'
    full_name = f'{fname} {lname}'.strip()  # Nom complet pour la sidebar

    # ── Retourne les nouvelles infos pour que le JS mette à jour l'interface ──
    # Le JS reçoit ces données et fait :
    #   document.querySelectorAll('.user-info .name').forEach(el => el.textContent = data.full_name)
    #   document.querySelectorAll('.avatar-btn').forEach(el => el.textContent = data.initials)
    return json_ok(
        data = {
            'initials':  initials,   # Nouvelles initiales de l'avatar (ex: "AD")
            'full_name': full_name,  # Nouveau nom complet (sidebar footer + topbar)
            'email':     email,      # Nouvel email (menu dropdown topbar)
        },
        message = 'Profil mis à jour avec succès !'  # showToast('Profil mis à jour avec succès !', 'success')
    )


# =============================================================================
# SECTION 11 — NOTIFICATIONS (modalNotifications — cloche topbar)
# Correspond à : renderNotifications(), markAllRead(), clearNotifications(),
#                addNotification() dans le JS du template
# =============================================================================
