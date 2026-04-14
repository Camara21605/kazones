<<<<<<< HEAD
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

# ─── Modèles de l'application ─────────────────────────────────────────────
# Ces modèles correspondent exactement aux objets JS du template :
#   let OFFRES = [...]  →  Offre
#   let FORMATIONS = [...]  →  Formation
#   let ACTUS = [...]  →  Actualite
#   let USERS = [...]  →  User
#   let ENTREPRISES = [...]  →  Entreprise
#   let CAND_OFFRES = [...]  →  CandidatureOffre
#   let CAND_FORMATIONS = [...]  →  CandidatureFormation
#   let MESSAGES = [...]  →  Message
#   let NOTIFICATIONS = [...]  →  Notification
from .models import (
    Offre,                  # Offres d'emploi  (title, company, location, status, date, salary, desc, deadline, contract_type)
    Formation,              # Formations       (title, cat, dur, price, desc, students)
    User, 
    CategorieFormation,      # Utilisateurs     (name, email, role, date, status)
    Entreprise,             # Entreprises      (name, secteur, email, phone, website, city, size, status, offres, desc, date)
    CandidatureOffre,       # Candidatures offres    (name, email, phone, offre, offreId, date, status, replied, cv, lettre, age, ville)
    CandidatureFormation,   # Candidatures formations(name, email, phone, formation, formationId, date, status, replied, motivation, niveau, ville)
    Message,                # Messages reçus   (nome, email, subject, body, date, read, attachment_name, attachment_url)
    Notification,           # Notifications    (text, icon, type, time_display, read, created_at)
    ParametresSite,         # Paramètres       (site_name, contact_email, phone, adresse, notif_messages, notif_inscriptions, notif_securite, notif_rapports)
)
# Importer toutes les vues auth séparées si besoin
from administrateur.views_auth.views_login import *
from administrateur.views_auth.views_register import *
# from administrateur.views_auth.views_modifier import *
# from administrateur.views_auth.views_mot_de_passe_oubliez import *
# from administrateur.views_auth.views_reinitialiser_mot_de_passe import *
# from administrateur.views_auth.views_envois_email_global import *
# from administrateur.views_auth.views_ajouter_entreprise import *
# from administrateur.views_auth.views_ajout_offre import *


# ─────────────────────────────────────────────────────────────────────────────
# HELPER — Vérification du rôle admin
# ─────────────────────────────────────────────────────────────────────────────

def est_admin(user):
    """Retourne True si l'utilisateur connecté est staff (administrateur K-OZONE)."""
    return user.is_authenticated and user.is_staff  # is_staff = administrateur dans Django
=======
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from administrateur.models import AbonneNewsletter
from recrutements.models import Candidature, DemandeRecrutement

# Importer toutes les vues auth separees si besoin
from administrateur.views_auth.views_ajouter_entreprise import *
from administrateur.views_auth.views_contact import (
    contact_page,
    newsletter_subscribe,
    traiter_contact,
)
from administrateur.views_auth.views_envois_email_global import *
from administrateur.views_auth.views_login import *
from administrateur.views_auth.views_modifier import *
from administrateur.views_auth.views_mot_de_passe_oubliez import *
from administrateur.views_auth.views_register import *
from administrateur.views_auth.views_reinitialiser_mot_de_passe import *


User = get_user_model()

>>>>>>> developpeur


# Raccourci de décorateurs : connexion requise + rôle admin
# À appliquer sur toutes les vues de ce fichier
def admin_required(view_func):
    """Décore une vue avec login_required + user_passes_test(est_admin)."""
    decorated = login_required(login_url='/login/')(                # Redirige vers /login/ si non connecté
        user_passes_test(est_admin, login_url='/login/')(view_func) # Redirige si connecté mais pas admin
    )
    return decorated


# ─────────────────────────────────────────────────────────────────────────────
# HELPER — Réponse JSON d'erreur (validation échouée)
# ─────────────────────────────────────────────────────────────────────────────

def json_error(message, status=400):
    """
<<<<<<< HEAD
    Retourne une JsonResponse d'erreur uniforme.
    Le JS du template vérifie data.success === false pour afficher showToast(..., 'danger').
    """
    return JsonResponse({'success': False, 'error': message}, status=status)  # status 400 = Bad Request


def json_ok(data=None, message=''):
    """
    Retourne une JsonResponse de succès uniforme.
    Le JS du template vérifie data.success === true pour appeler showToast(..., 'success').
    """
    payload = {'success': True, 'message': message}  # Payload de base
    if data:
        payload.update(data)  # Fusionne les données supplémentaires (ex: nouvel objet créé)
    return JsonResponse(payload)  # Réponse 200 OK


# ─────────────────────────────────────────────────────────────────────────────
# HELPER — Sérialisation des modèles en dict Python (pour JSON)
# Ces fonctions retournent exactement la même structure que les objets JS du template
# ─────────────────────────────────────────────────────────────────────────────

def serialize_offre(o):
    """
    Convertit un objet Offre en dict compatible avec let OFFRES = [{...}] du JS.
    Champs : id, title, company, location, status, date, salary, desc, deadline, contract_type
    """
    return {
        'id':            o.id,                                              # Identifiant unique (utilisé par editOffre(id), delOffre(id))
        'title':         o.titre,                                           # Titre du poste (colonne 1 du tableau HTML)
        'company':       o.entreprise.name,                                         # Entreprise (colonne 2)
        'location':      o.localisation,                                        # Localisation (colonne 3 — id="off_loc")
        'status':        o.status,                                          # Statut : active | pending | closed (id="off_status")
        'date':          str(o.date_creation),                                       # Date de publication (colonne 5)
        'salary':        o.salaire or '',                                    # Salaire optionnel (id="off_salary")
        'desc':          o.description or '',                                      # Description (id="off_desc")
        'deadline':      str(o.date_limite) if o.date_limite else '',             # Date limite (id="off_deadline")
        'contract_type': o.type_contrat or '',                         # Type contrat CDI/CDD/Stage/Freelance (id="off_type")
    }



def serialize_formation(f):
    """
    Convertit un objet Formation en dict compatible avec let FORMATIONS = [{...}] du JS.
    Champs : id, title, cat, dur, price, desc, students
    """
    return {
        'id':       f.id,           # Identifiant (utilisé par editFormation(id), delFormation(id))
        'title':    f.titre,        # Titre de la formation (id="form_title")
        'cat':      f.categorie.nom,          # Catégorie : Technologie | Gestion | Langues | Finance (id="form_cat")
        'dur':      f.duree or '',    # Durée ex: "3 mois" (id="form_dur")
        'price':    str(f.prix) if f.prix else '',  # Prix ex: "1 500 000 GNF" (id="form_price")
        'desc':     f.description or '',   # Description (id="form_desc")
        'students': f.students,     # Nombre d'apprenants inscrits (affiché dans la card)
    }



def serialize_user(u):
    """
    Convertit un objet UtilisateurKozone en dict compatible avec let USERS = [{...}] du JS.
    Champs : id, name, email, role, date, status
    """
    return {
        'id':     u.id,             # Identifiant (utilisé par editUser(id), delUser(id))
        'name': f"{u.prenom} {u.nom}",           # Nom complet (id="user_name" / id="edit_user_name")
        'email':  u.email,          # Email (id="user_email" / id="edit_user_email")
        'role':   u.role,           # Rôle : user | recruteur | admin (id="user_role")
        'date':   str(u.date_creation),      # Date d'inscription (colonne "Inscrit le")
    }





def serialize_entreprise(e):
    """
    Convertit un objet Entreprise en dict compatible avec let ENTREPRISES = [{...}] du JS.
    Champs : id, name, secteur, email, phone, website, city, size, status, offres, desc, date
    """
    return {
        'id':      e.id,                # Identifiant (utilisé par editEntreprise(id), delEntreprise(id))
        'name':    e.name,              # Nom de l'entreprise (id="ent_name")
        'secteur': e.secteur,           # Secteur d'activité (id="ent_secteur")
        'email':   e.email,             # Email professionnel (id="ent_email")
        'phone':   e.phone or '',       # Téléphone (id="ent_phone")
        'website': e.website or '',     # Site web (id="ent_website")
        'city':    e.city or 'Conakry', # Ville (id="ent_city")
        'size':    e.size or '1-10',    # Taille : 1-10 | 11-50 | 51-200 | 200+ (id="ent_size")
        'status':  e.status,            # Statut : verified | pending | suspended (id="ent_status")
        'offres':  e.offre,            # Nombre d'offres publiées (colonne "Offres")
        'desc':    e.desc or '',        # Description (id="ent_desc")
        'date':    str(e.date),         # Date d'ajout (colonne "Ajoutée le")
    }


def serialize_cand_offre(c):
    """
    Convertit un objet CandidatureOffre en dict compatible avec let CAND_OFFRES = [{...}] du JS.
    """
    return {
        'id':      c.id,                    # Identifiant (utilisé par openViewCand, openReplyCand)
        'name':    c.name,                  # Nom du candidat (colonne "Candidat")
        'email':   c.email,                 # Email du candidat
        'phone':   c.phone or '',           # Téléphone
        'offre':   c.offre,                 # Titre de l'offre postulée (colonne "Offre postulée")
        'offreId': c.offre_id_ref,          # ID de l'offre liée (pour le filtre id="candOffOffre")
        'date':    str(c.date),             # Date de candidature (colonne "Date")
        'status':  c.status,                # Statut : pending | accepted | rejected | interview
        'replied': c.replied,               # True/False → badge "Répondu" ou "En attente" (colonne "Réponse")
        'cv':      c.cv or '',              # Nom du fichier CV
        'lettre':  c.lettre or '',          # Lettre de motivation
        'age':     c.age or '',             # Âge du candidat
        'ville':   c.ville or '',           # Ville du candidat
    }


def serialize_cand_formation(c):
    """
    Convertit un objet CandidatureFormation en dict compatible avec let CAND_FORMATIONS = [{...}] du JS.
    """
    return {
        'id':          c.id,                    # Identifiant
        'name':        c.name,                  # Nom du candidat
        'email':       c.email,                 # Email
        'phone':       c.phone or '',           # Téléphone
        'formation':   c.formation,             # Titre de la formation (colonne "Formation")
        'formationId': c.formation_id_ref,      # ID de la formation (pour le filtre id="candFormFormation")
        'date':        str(c.date),             # Date d'inscription
        'status':      c.status,                # Statut : pending | accepted | rejected | completed
        'replied':     c.replied,               # Badge répondu/en attente
        'motivation':  c.motivation or '',      # Motivation
        'niveau':      c.niveau or '',          # Niveau : Débutant | Intermédiaire | Avancé
        'ville':       c.ville or '',           # Ville
    }


def serialize_message(m):
    """
    Convertit un objet Message en dict compatible avec let MESSAGES = [{...}] du JS.
    Champs : id, nome, email, subject, body, date, read, attachment
    """
    return {
        'id':      m.id,                                                        # Identifiant (utilisé par openViewModal(id))
        'name':    m.name,                                                      # Nom de l'expéditeur (colonne "Expéditeur")
        'email':   m.email,                                                     # Email de l'expéditeur (id="viewEmail")
        'subject': m.subject,                                                   # Sujet (colonne "Objet" + id="viewSubject")
        'body':    m.body,                                                      # Corps du message (id="viewBody")
        'date':    str(m.date),                                                 # Date (colonne "Date" + id="viewDate")
        'read':    m.read,                                                      # True/False → badge Lu/Non lu
        'attachment': {'name': m.attachment_name, 'url': m.attachment_url}     # Pièce jointe (id="viewAttach")
                       if m.attachment_name else None,                          # None si pas de pièce jointe
    }


def serialize_notification(n):
    """
    Convertit un objet Notification en dict compatible avec let NOTIFICATIONS = [{...}] du JS.
    Champs : id, text, icon, type, time, read
    """
    return {
        'id':   n.id,               # Identifiant (utilisé par notification_mark_read)
        'text': n.text,             # Texte de la notification (affiché dans le panel)
        'icon': n.icon,             # Icône Bootstrap Icons ex: "envelope-fill"
        'type': n.type,             # Type couleur : primary | success | warning | danger
        'time': n.time_display,     # Texte d'heure ex: "Il y a 5 min" (affiché sous le texte)
        'read': n.read,             # True → fond transparent | False → fond bleu clair
    }


# =============================================================================
# VUE PRINCIPALE — UNE SEULE PAGE HTML (SPA)
# Le JS navigate() gère l'affichage des sections, donc Django ne rend
# qu'un seul template. Les données initiales sont injectées en JSON
# dans des variables JS via le template Django.
# =============================================================================

# @admin_required
def admin_dashboard(request):
    """
    Vue principale unique du tableau de bord K-OZONE.

    Fonctionnement :
      • Rend le template HTML complet (avec sidebar, topbar, toutes les pages)
      • Injecte toutes les données initiales en JSON dans des variables JS
        via des blocs {{ ... | safe }} dans le template
      • Le JavaScript navigate() du template s'occupe ensuite d'afficher
        la bonne section (.page.active) sans rechargement de page

    Données injectées dans le template (remplacent les let ... = [...] du HTML) :
      - offres_json         →  let OFFRES = {{ offres_json|safe }};
      - formations_json     →  let FORMATIONS = {{ formations_json|safe }};
      - actus_json          →  let ACTUS = {{ actus_json|safe }};
      - users_json          →  let USERS = {{ users_json|safe }};
      - entreprises_json    →  let ENTREPRISES = {{ entreprises_json|safe }};
      - cand_offres_json    →  let CAND_OFFRES = {{ cand_offres_json|safe }};
      - cand_formations_json→  let CAND_FORMATIONS = {{ cand_formations_json|safe }};
      - messages_json       →  let MESSAGES = {{ messages_json|safe }};
      - notifications_json  →  let NOTIFICATIONS = {{ notifications_json|safe }};
      - stats               →  variables de stat-cards du dashboard
      - admin_info          →  infos de l'admin connecté (topbar, sidebar footer)
      - parametres          →  paramètres du site (page-parametres)
    """

    # ── Données pour les tableaux JS (sérialisées en JSON) ────────────────

    # Toutes les offres triées par date décroissante → let OFFRES = [...]
    # APRÈS (correct) :
    offres_qs = Offre.objects.all().order_by('-date_creation')

    offres_json = json.dumps([serialize_offre(o) for o in offres_qs], ensure_ascii=False)

    # Toutes les formations → let FORMATIONS = [...]
    formations_qs = Formation.objects.all().order_by('-id')
    formations_json = json.dumps([serialize_formation(f) for f in formations_qs], ensure_ascii=False)

   

    # # Tous les utilisateurs → let USERS = [...]
    users_qs  = User.objects.all().order_by('-date_creation')
    users_json = json.dumps([serialize_user(u) for u in users_qs], ensure_ascii=False)

    # Toutes les entreprises → let ENTREPRISES = [...]
    entreprises_qs = Entreprise.objects.all().order_by('-date')
    entreprises_json = json.dumps([serialize_entreprise(e) for e in entreprises_qs], ensure_ascii=False)

    # Toutes les candidatures offres → let CAND_OFFRES = [...]
    cand_offres_qs = CandidatureOffre.objects.all().order_by('-date')
    cand_offres_json = json.dumps([serialize_cand_offre(c) for c in cand_offres_qs], ensure_ascii=False)

    # Toutes les candidatures formations → let CAND_FORMATIONS = [...]
    cand_formations_qs = CandidatureFormation.objects.all().order_by('-date')
    cand_formations_json = json.dumps([serialize_cand_formation(c) for c in cand_formations_qs], ensure_ascii=False)

    # Tous les messages triés par date décroissante → let MESSAGES = [...]
    messages_qs = Message.objects.all().order_by('-date')
    messages_json = json.dumps([serialize_message(m) for m in messages_qs], ensure_ascii=False)

    # Toutes les notifications → let NOTIFICATIONS = [...]
    notifications_qs = Notification.objects.all().order_by('-created_at')[:50]
    notifications_json = json.dumps([serialize_notification(n) for n in notifications_qs], ensure_ascii=False)

    # ── Statistiques du Dashboard (stat-cards de la page dashboard) ────────

    stats = {
        # Stat-card "Utilisateurs inscrits" (stat-num dans .stats-grid)
        'total_users':      User.objects.count(),

        # Stat-card "Offres actives"
        'total_offres_actives': Offre.objects.filter(status='active').count(),

        # Stat-card "Formations publiées"
        'total_formations': Formation.objects.count(),

        # Stat-card "Messages reçus" — id="dashMsgCount"
        'total_messages':   Message.objects.count(),

        # Stat-change "X non lu(s)" — id="dashUnreadChange"
        'messages_non_lus': Message.objects.filter(read=False).count(),

        # Stat-card "Candidatures total" — id="dashCandCount"
        'total_candidatures': CandidatureOffre.objects.count() + CandidatureFormation.objects.count(),

        # Section "Aperçu rapide" — barre de progression "Offres pourvues"
        'offres_pourvues':  Offre.objects.filter(status='closed').count(),
        'total_offres':     Offre.objects.count(),

        # Section "Aperçu rapide" — barre de progression "Formations complètes"
        'formations_completes': Formation.objects.filter(completed=True).count(),
    }

    # ── Badge notification (id="notifBadge" dans la topbar) ───────────────
    notif_non_lues = Notification.objects.filter(read=False).count()  # Nombre de notifications non lues

    # ── Informations de l'admin connecté (topbar avatar + sidebar footer) ─
    admin_info = {
        'fname':    request.user.prenom or 'Admin',                                 # Prénom affiché dans la sidebar
        'lname':    request.user.nom or 'K-OZONE',                                # Nom affiché dans la sidebar
        'email':    request.user.email or 'admin@k-ozone.com',                          # Email affiché dans le menu avatar
        'phone':    request.user.telephone or '+224 620 000 000',                 # Téléphone (champ custom)
        'initials': (                                                                    # Initiales pour l'avatar (ex: "AD")
            (request.user.prenom[:1] + request.user.nom[:1]).upper()
            if request.user.prenom else 'AD'
        ),
    }

    # ── Paramètres du site (page-parametres) ──────────────────────────────
    parametres, _ = ParametresSite.objects.get_or_create(pk=1)  # Singleton : un seul enregistrement de paramètres

    # ── Contexte final transmis au template ───────────────────────────────
    context = {
        # Données JSON pour initialiser les tableaux JavaScript (remplacent les let ... du HTML)
        'offres_json':           offres_json,           # → let OFFRES = {{ offres_json|safe }};
        'formations_json':       formations_json,       # → let FORMATIONS = {{ formations_json|safe }};
        'users_json':            users_json,            # → let USERS = {{ users_json|safe }};
        'entreprises_json':      entreprises_json,      # → let ENTREPRISES = {{ entreprises_json|safe }};
        'cand_offres_json':      cand_offres_json,      # → let CAND_OFFRES = {{ cand_offres_json|safe }};
        'cand_formations_json':  cand_formations_json,  # → let CAND_FORMATIONS = {{ cand_formations_json|safe }};
        'messages_json':         messages_json,         # → let MESSAGES = {{ messages_json|safe }};
        'notifications_json':    notifications_json,    # → let NOTIFICATIONS = {{ notifications_json|safe }};

        # Statistiques du dashboard
        'stats':            stats,

        # Badge notifications dans la topbar
        'notif_non_lues':   notif_non_lues,

        # Informations de l'admin connecté
        'admin_info':       admin_info,

        # Paramètres du site pour la page Paramètres
        'parametres':       parametres,

        # Ajoute cette ligne dans le contexte (ligne ~432)
        'entreprises': Entreprise.objects.filter(status='verified').order_by('name'),

        # URL CSRF pour les appels AJAX POST (injectée dans un meta tag ou variable JS)
        # Le template doit avoir : <meta name="csrf-token" content="{{ csrf_token }}">
        # Et le JS doit lire : const CSRF_TOKEN = document.querySelector('[name=csrf-token]').content;
    }

    return render(request, 'administrateur/administrateur.html', context)  # Rendu du template HTML principal





@admin_required
@require_POST
def ajax_user_edit(request, pk):
    """
    Modifie un utilisateur.
    Appelé par saveUser() quand l'admin clique sur "Enregistrer" dans modalEditUser.

    Champs POST (ids HTML du modal) :
      edit_user_name   → Nom complet (id="edit_user_name")
      edit_user_email  → Email       (id="edit_user_email")
      edit_user_role   → Rôle        (id="edit_user_role")
      edit_user_status → Statut      (id="edit_user_status" : active | inactive)
    """

    user = get_object_or_404(User, pk=pk)

    prenom   = request.POST.get('edit_user_name', '').strip()   # id="edit_user_name"
    email  = request.POST.get('edit_user_email', '').strip()  # id="edit_user_email"
    role   = request.POST.get('edit_user_role', '').strip()   # id="edit_user_role"
    status = request.POST.get('edit_user_status', '').strip() # id="edit_user_status"

    if not prenom:
        return json_error('Le nom est requis.')

    if not email:
        return json_error('L\'email est requis.')

    # Vérification unicité email (sauf pour l'utilisateur lui-même)
    if User.objects.filter(email=email).exclude(pk=pk).exists():
        return json_error(f'L\'email "{email}" est déjà utilisé par un autre utilisateur.')

    roles_valides = ['user', 'recruteur', 'admin']
    if role and role not in roles_valides:
        return json_error('Rôle invalide.')


    # ── Mise à jour ────────────────────────────────────────────────────────
    user.prenom   = prenom
    user.email  = email
    user.role   = role or user.role
    user.save()

    return json_ok(
        data    = {'user': serialize_user(user)},
        message = 'Utilisateur modifié !'
    )


@admin_required
@require_POST
def ajax_user_delete(request, pk):
    """
    Supprime un utilisateur.
    Appelé par delUser(id) dans le JS après confirm().
    Protège la suppression du dernier admin.
    """

    # APRÈS (correct)
    user = get_object_or_404(User, pk=pk)
    if user.role == 'admin' and User.objects.filter(role='admin').count() == 1:
        return json_error('Impossible de supprimer le dernier administrateur du système.')
    nom = f"{user.prenom} {user.nom}"
    user.delete()
    return json_ok(message=f'Utilisateur "{nom}" supprimé.')




# =============================================================================
# SECTION 1 — OFFRES D'EMPLOI
# Correspond à : addOffre(), saveOffre(), delOffre() dans le JS du template
# =============================================================================

@admin_required
@require_POST
def ajax_offre_add(request):
    """
    Crée une nouvelle offre d'emploi.
    Appelé par addOffre() dans le JS quand l'admin clique sur "Publier" dans modalAddOffre.

    Champs POST attendus (correspondent aux id="..." du modal HTML) :
      off_title    → Titre du poste          (input, required)
      off_company  → Entreprise              (input, required)
      off_loc      → Localisation            (input, défaut "Conakry, Guinée")
      off_type     → Type de contrat         (select : CDI | CDD | Stage | Freelance)
      off_salary   → Salaire                 (input, optionnel)
      off_deadline → Date limite             (input type="date", optionnel)
      off_desc     → Description             (textarea, required)

    Retourne :
      {success: true, offre: {...}}  → le JS fait OFFRES.unshift(data.offre) puis renderOffres()
      {success: false, error: "..."}  → le JS fait showToast(data.error, 'danger')
    """

    # ── Lecture des champs POST (noms = id HTML sans le préfixe "off_") ──
    titre    = request.POST.get('off_title', '').strip()    # id="off_title" — Titre du poste (obligatoire)
    entreprise  = request.POST.get('off_company', '').strip()  # id="off_company" — Entreprise (obligatoire)
    localisation = request.POST.get('off_loc', 'Conakry, Guinée').strip()  # id="off_loc" — Localisation
    contrat = request.POST.get('off_type', 'CDI').strip()  # id="off_type" — Type de contrat
    salaire   = request.POST.get('off_salary', '').strip()   # id="off_salary" — Salaire (optionnel)
    date_limite = request.POST.get('off_deadline', '').strip() # id="off_deadline" — Date limite (optionnel)
    description     = request.POST.get('off_desc', '').strip()     # id="off_desc" — Description (obligatoire)

    # ── Validation : champs obligatoires ──────────────────────────────────
    if not titre:
        # Le JS attend {success: false, error: "..."} pour showToast(..., 'danger')
        return json_error('Le titre du poste est requis.')

    if not entreprise:
        return json_error('Le nom de l\'entreprise est requis.')

    if not description:
        return json_error('La description est requise.')

    # ── Validation : type de contrat parmi les options du select HTML ──────
    types_contrat_valide = ['CDI', 'CDD', 'Stage', 'Freelance']  # Options de id="off_type"
    if contrat not in types_contrat_valide:
        return json_error(f'Type de contrat invalide. Valeurs acceptées : {", ".join(types_contrat_valide)}')

    # ── Création en base de données ────────────────────────────────────────
   # APRÈS (correct) :
    entreprise_obj = Entreprise.objects.filter(name=entreprise).first()
    if not entreprise_obj:
        return json_error("Cette entreprise n'existe pas dans la base de données.")

    offre = Offre.objects.create(
        titre       = titre,
        entreprise  = entreprise_obj,    # ← objet ForeignKey
        localisation= localisation or 'Conakry, Guinée',
        type_contrat= contrat,           # ← vrai nom du champ
        salaire     = salaire or None,
        date_limite = date_limite or None,
        description = description,
        status      = 'pending',
        # date_creation est auto → ne pas passer
    )

    # ── Retourne le nouvel objet sérialisé pour que le JS fasse OFFRES.unshift(data.offre) ──
    return json_ok(
        data    = {'offre': serialize_offre(offre)},    # Nouvel objet offre (même structure que let OFFRES)
        message = 'Offre publiée avec succès !'         # Texte du showToast(..., 'success')
    )



@admin_required
@require_POST
def ajax_offre_edit(request, pk):
    """
    Modifie une offre existante.
    Appelé par saveOffre() dans le JS quand l'admin clique sur "Enregistrer" dans modalEditOffre.

    Champs POST attendus (correspondent aux id="edit_off_..." du modal HTML) :
      edit_off_title    → Titre du poste     (input)
      edit_off_company  → Entreprise         (input)
      edit_off_loc      → Localisation       (input)
      edit_off_type     → Type de contrat    (select)
      edit_off_salary   → Salaire            (input)
      edit_off_status   → Statut             (select : active | pending | closed)
      edit_off_desc     → Description        (textarea)

    Retourne :
      {success: true, offre: {...}}  → le JS met à jour OFFRES[i] puis renderOffres()
    """
    
    offre = get_object_or_404(Offre, pk=pk)

    titre        = request.POST.get('edit_off_title',   '').strip()
    entreprise   = request.POST.get('edit_off_company', '').strip()
    localisation = request.POST.get('edit_off_loc',     '').strip()
    contrat      = request.POST.get('edit_off_type',    'CDI').strip()
    salaire      = request.POST.get('edit_off_salary',  '').strip()
    status       = request.POST.get('edit_off_status',  '').strip()
    description  = request.POST.get('edit_off_desc',    '').strip()

    # Validation des champs obligatoires
    if not titre:
        return json_error('Le titre du poste est requis.')
    if not entreprise:
        return json_error('Le nom de l\'entreprise est requis.')

    # Validation du statut
    statuts_valides = ['active', 'pending', 'closed']
    if status and status not in statuts_valides:
        return json_error(f'Statut invalide. Valeurs acceptées : {", ".join(statuts_valides)}')

    # Validation du type de contrat
    types_valides = ['CDI', 'CDD', 'Stage', 'Freelance']
    if contrat and contrat not in types_valides:
        return json_error(f'Type de contrat invalide.')

    # Mise à jour des champs simples (toujours sauvegardés)
    offre.titre        = titre
    offre.localisation = localisation or offre.localisation
    offre.type_contrat = contrat or offre.type_contrat
    offre.salaire      = salaire or None
    offre.status       = status or offre.status
    offre.description  = description or offre.description

    # Mise à jour de l'entreprise (seulement si elle existe en base)
    entreprise_obj = Entreprise.objects.filter(name=entreprise).first()
    if entreprise_obj:
        offre.entreprise = entreprise_obj
    # Si introuvable → on garde l'ancienne entreprise, pas d'erreur bloquante

    offre.save()  # ← sauvegarde TOUJOURS, qu'il y ait une entreprise ou non

    return json_ok(
        data    = {'offre': serialize_offre(offre)},
        message = 'Offre modifiée avec succès !'
    )


@admin_required
@require_POST
def ajax_offre_delete(request, pk):
    """
    Supprime une offre.
    Appelé par delOffre(id) dans le JS après confirm('Supprimer cette offre ?').

    Retourne :
      {success: true}  → le JS fait OFFRES = OFFRES.filter(o => o.id !== id) puis renderOffres()
    """

    offre = get_object_or_404(Offre, pk=pk)  # Vérifie existence avant suppression
    titre = offre.titre                       # Mémorise le titre pour le message
    offre.delete()                            # Suppression définitive

    return json_ok(message=f'Offre "{titre}" supprimée.')  # showToast('Offre supprimée', 'danger') en JS


# =============================================================================
# SECTION 2 — FORMATIONS
# Correspond à : addFormation(), saveFormation(), delFormation() dans le JS
# =============================================================================

@admin_required
@require_POST
def ajax_formation_add(request):
    """
    Crée une nouvelle formation.
    Appelé par addFormation() quand l'admin clique sur "Publier" dans modalAddFormation.

    Champs POST (ids HTML du modal) :
      form_title → Titre        (input, required)
      form_cat   → Catégorie    (select : Technologie | Gestion | Langues | Finance)
      form_dur   → Durée        (input ex: "3 mois")
      form_price → Prix         (input ex: "1 500 000 GNF")
      form_desc  → Description  (textarea, required)
    """

    titre = request.POST.get('form_title', '').strip()  # id="form_title"
    categorie   = request.POST.get('form_cat', '').strip()    # id="form_cat"
    duree   = request.POST.get('form_dur', '').strip()    # id="form_dur"
    modalite = request.POST.get('form_modalite', 'Présentiel').strip()
    prix = request.POST.get('form_price', '').strip()  # id="form_price"
    description  = request.POST.get('form_desc', '').strip()   # id="form_desc"

    # ── Validation ─────────────────────────────────────────────────────────
    if not titre:
        return json_error('Le titre de la formation est requis.')

    # APRÈS (correct) :
    if not description:
        return json_error('La description est requise.')
   

    # Validation catégorie : doit correspondre aux options du select HTML
    cats_valides = ['Technologie', 'Gestion', 'Langues', 'Finance']
    
    # ── Création ──────────────────────────────────────────────────────────
    # Pour la ForeignKey categorie, il faut un objet :
    cat_obj, _ = CategorieFormation.objects.get_or_create(nom=categorie or 'Technologie')

    formation = Formation.objects.create(
        titre       = titre,
        categorie   = cat_obj,      # ← objet ForeignKey
        duree       = duree or '',
        prix        = prix or None,
        modalite    = modalite,
        description = description,
        students    = 0,
        completed   = False,
    )

    return json_ok(
        data    = {'formation': serialize_formation(formation)},
        message = 'Formation publiée avec succès !'
    )


@admin_required
@require_POST
def ajax_formation_edit(request, pk):
    """
    Modifie une formation existante.
    Appelé par saveFormation() quand l'admin clique sur "Enregistrer" dans modalEditFormation.

    Champs POST (ids HTML du modal) :
      edit_form_title → Titre       (id="edit_form_title")
      edit_form_cat   → Catégorie   (id="edit_form_cat")
      edit_form_dur   → Durée       (id="edit_form_dur")
      edit_form_price → Prix        (id="edit_form_price")
      edit_form_desc  → Description (id="edit_form_desc")
    """

    formation = get_object_or_404(Formation, pk=pk)

    titre = request.POST.get('edit_form_title', '').strip()  # id="edit_form_title"
    categorie   = request.POST.get('edit_form_cat', '').strip()    # id="edit_form_cat"
    duree   = request.POST.get('edit_form_dur', '').strip()    # id="edit_form_dur"
    modalite = request.POST.get('edit_form_modalite', '').strip()
    prix = request.POST.get('edit_form_price', '').strip()  # id="edit_form_price"
    description  = request.POST.get('edit_form_desc', '').strip()   # id="edit_form_desc"

    if not titre:
        return json_error('Le titre est requis.')
    if not description:
        return json_error("la description est requise")

    if modalite:
        formation.modalite = modalite

    # ── Mise à jour ────────────────────────────────────────────────────────
    formation.titre = titre
    # APRÈS (correct) :
    if categorie:
        cat_obj, _ = CategorieFormation.objects.get_or_create(nom=categorie)
        formation.categorie = cat_obj
    formation.duree   = duree or formation.duree
    formation.prix = prix or formation.prix
    formation.description  = description or formation.description
    formation.save()

    return json_ok(
        data    = {'formation': serialize_formation(formation)},
        message = 'Formation modifiée !'
    )


@admin_required
@require_POST
def ajax_formation_delete(request, pk):
    """
    Supprime une formation.
    Appelé par delFormation(id) dans le JS après confirm().
    """

    formation = get_object_or_404(Formation, pk=pk)
    titre = formation.titre
    formation.delete()

    return json_ok(message=f'Formation "{titre}" supprimée.')


# =============================================================================
# SECTION 4 — UTILISATEURS
# Correspond à : addUser(), saveUser(), delUser() dans le JS
# =============================================================================


# =============================================================================
# SECTION 5 — ENTREPRISES
# Correspond à : addEntreprise(), saveEntreprise(), delEntreprise() dans le JS
# =============================================================================

@admin_required
@require_POST
def ajax_entreprise_add(request):
    """
    Crée une nouvelle entreprise.
    Appelé par addEntreprise() quand l'admin clique sur "Ajouter" dans modalAddEntreprise.

    Champs POST (ids HTML du modal) :
      ent_name    → Nom de l'entreprise  (input, required)
      ent_secteur → Secteur d'activité   (select, required)
      ent_email   → Email professionnel  (input, required)
      ent_phone   → Téléphone            (input, optionnel)
      ent_website → Site web             (input, optionnel)
      ent_city    → Ville                (input, défaut "Conakry")
      ent_size    → Taille               (select : 1-10 | 11-50 | 51-200 | 200+)
      ent_status  → Statut               (select : pending | verified | suspended)
      ent_desc    → Description          (textarea, optionnel)
    """

    name    = request.POST.get('ent_name', '').strip()      # id="ent_name" — obligatoire
    secteur = request.POST.get('ent_secteur', '').strip()   # id="ent_secteur" — obligatoire
    email   = request.POST.get('ent_email', '').strip()     # id="ent_email" — obligatoire
    phone   = request.POST.get('ent_phone', '').strip()     # id="ent_phone"
    website = request.POST.get('ent_website', '').strip()   # id="ent_website"
    city    = request.POST.get('ent_city', 'Conakry').strip()  # id="ent_city"
    size    = request.POST.get('ent_size', '1-10').strip()  # id="ent_size"
    status  = request.POST.get('ent_status', 'pending').strip()  # id="ent_status"
    desc    = request.POST.get('ent_desc', '').strip()      # id="ent_desc"

    # ── Validation ─────────────────────────────────────────────────────────
    if not name:
        return json_error('Le nom de l\'entreprise est requis.')

    if not email:
        return json_error('L\'email professionnel est requis.')

    if '@' not in email:
        return json_error('L\'adresse email est invalide.')

    # Unicité de l'email d'entreprise
    if Entreprise.objects.filter(email=email).exists():
        return json_error(f'Une entreprise avec l\'email "{email}" existe déjà.')

    # Validation statut parmi les options du select HTML
    statuts_valides = ['pending', 'verified', 'suspended']
    if status not in statuts_valides:
        return json_error('Statut invalide.')

    # Validation taille parmi les options du select HTML
    tailles_valides = ['1-10', '11-50', '51-200', '200+']
    if size not in tailles_valides:
        return json_error('Taille invalide.')

    # ── Création ──────────────────────────────────────────────────────────
    entreprise = Entreprise.objects.create(
        name    = name,
        secteur = secteur or 'Technologie',
        email   = email,
        phone   = phone or None,
        website = website or None,
        city    = city or 'Conakry',
        size    = size,
        status  = status,
        desc    = desc or None,
        offre  = 0,                        # 0 offres à la création
       
    )

    return json_ok(
        data    = {'entreprise': serialize_entreprise(entreprise)},
        message = 'Entreprise ajoutée !'
    )


@admin_required
@require_POST
def ajax_entreprise_edit(request, pk):
    """
    Modifie une entreprise.
    Appelé par saveEntreprise() quand l'admin clique sur "Enregistrer" dans modalEditEntreprise.

    Champs POST (ids HTML du modal) :
      edit_ent_name    → Nom       (id="edit_ent_name")
      edit_ent_secteur → Secteur   (id="edit_ent_secteur")
      edit_ent_email   → Email     (id="edit_ent_email")
      edit_ent_phone   → Téléphone (id="edit_ent_phone")
      edit_ent_website → Site web  (id="edit_ent_website")
      edit_ent_city    → Ville     (id="edit_ent_city")
      edit_ent_size    → Taille    (id="edit_ent_size")
      edit_ent_status  → Statut    (id="edit_ent_status")
      edit_ent_desc    → Desc      (id="edit_ent_desc")
    """

    entreprise = get_object_or_404(Entreprise, pk=pk)

    name    = request.POST.get('edit_ent_name', '').strip()     # id="edit_ent_name"
    secteur = request.POST.get('edit_ent_secteur', '').strip()  # id="edit_ent_secteur"
    email   = request.POST.get('edit_ent_email', '').strip()    # id="edit_ent_email"
    phone   = request.POST.get('edit_ent_phone', '').strip()    # id="edit_ent_phone"
    website = request.POST.get('edit_ent_website', '').strip()  # id="edit_ent_website"
    city    = request.POST.get('edit_ent_city', '').strip()     # id="edit_ent_city"
    size    = request.POST.get('edit_ent_size', '').strip()     # id="edit_ent_size"
    status  = request.POST.get('edit_ent_status', '').strip()   # id="edit_ent_status"
    desc    = request.POST.get('edit_ent_desc', '').strip()     # id="edit_ent_desc"

    if not name:
        return json_error('Le nom est requis.')

    # Unicité email (sauf pour l'entreprise elle-même)
    if email and Entreprise.objects.filter(email=email).exclude(pk=pk).exists():
        return json_error(f'L\'email "{email}" est déjà utilisé.')

    statuts_valides = ['pending', 'verified', 'suspended']
    if status and status not in statuts_valides:
        return json_error('Statut invalide.')

    # ── Mise à jour ────────────────────────────────────────────────────────
    entreprise.name    = name
    entreprise.secteur = secteur or entreprise.secteur
    entreprise.email   = email or entreprise.email
    entreprise.phone   = phone or entreprise.phone
    entreprise.website = website or entreprise.website
    entreprise.city    = city or entreprise.city
    entreprise.size    = size or entreprise.size
    entreprise.status  = status or entreprise.status
    entreprise.desc    = desc or entreprise.desc
    entreprise.save()

    return json_ok(
        data    = {'entreprise': serialize_entreprise(entreprise)},
        message = 'Entreprise modifiée !'
    )


@admin_required
@require_POST
def ajax_entreprise_delete(request, pk):
    """Supprime une entreprise. Appelé par delEntreprise(id) dans le JS."""
    entreprise = get_object_or_404(Entreprise, pk=pk)
    nom = entreprise.name
    entreprise.delete()
    return json_ok(message=f'Entreprise "{nom}" supprimée.')


# =============================================================================
# SECTION 6 — CANDIDATURES OFFRES
# Correspond à : changement de statut (Accepter/Refuser/Entretien) + suppression
# dans les boutons du tableau HTML (renderCandOffres dans le JS)
# =============================================================================

@admin_required
@require_POST
def ajax_cand_offre_statut(request, pk):
    """
    Change le statut d'une candidature à une offre d'emploi.
    Appelé par les boutons "Accepter" / "Refuser" / "Entretien" dans la colonne "Réponse" du tableau.
    Les boutons sont générés par renderCandOffres() dans le JS.

    Champs POST :
      status → Nouveau statut (pending | accepted | rejected | interview)
    """

    cand = get_object_or_404(CandidatureOffre, pk=pk)

    nouveau_statut = request.POST.get('status', '').strip()  # Nouveau statut envoyé par le bouton cliqué

    # Validation : doit être parmi les 4 statuts gérés par le JS
    statuts_valides = ['pending', 'accepted', 'rejected', 'interview']
    if nouveau_statut not in statuts_valides:
        return json_error(f'Statut invalide. Valeurs : {", ".join(statuts_valides)}')

    cand.status  = nouveau_statut  # Mise à jour du statut
    cand.replied = nouveau_statut in ['accepted', 'rejected', 'interview']  # Marque comme répondu si décision prise
    cand.save()

    # Envoi de l'email de réponse si body fourni
    reply_body = request.POST.get('reply_body', '').strip()
    reply_to   = request.POST.get('reply_to', '').strip()

    if reply_body and reply_to:
        try:
            subject = request.POST.get('reply_subject', f'Réponse à votre candidature : {cand.offre}')
            send_mail(
                subject        = subject,
                message        = reply_body,
                from_email     = settings.DEFAULT_FROM_EMAIL,
                recipient_list = [reply_to],
                fail_silently  = False,
            )
        except Exception as e:
            # Statut sauvegardé mais email échoué
            return json_ok(
                data    = {'cand': serialize_cand_offre(cand)},
                message = f'Statut mis à jour, mais erreur email : {str(e)}'
            )

    return json_ok(
        data    = {'cand': serialize_cand_offre(cand)},
        message = f'Candidature mise à jour : {nouveau_statut}.'
    )


@admin_required
@require_POST
def ajax_cand_offre_delete(request, pk):
    """
    Supprime une candidature offre.
    Appelé par le bouton poubelle dans renderCandOffres() du JS.
    """
    cand = get_object_or_404(CandidatureOffre, pk=pk)
    cand.delete()
    return json_ok(message='Candidature supprimée.')


# =============================================================================
# SECTION 7 — CANDIDATURES FORMATIONS
# Correspond à : changement de statut + suppression dans renderCandFormations() du JS
# =============================================================================

@admin_required
@require_POST
def ajax_cand_formation_statut(request, pk):
    """
    Change le statut d'une inscription à une formation.
    Appelé par les boutons de statut dans le tableau candidatures-formations.

    Champs POST :
      status → Nouveau statut (pending | accepted | rejected | completed)
    """

    cand = get_object_or_404(CandidatureFormation, pk=pk)

    nouveau_statut = request.POST.get('status', '').strip()

    # Validation : 'completed' est spécifique aux formations (pas dans les candidatures offres)
    statuts_valides = ['pending', 'accepted', 'rejected', 'completed']
    if nouveau_statut not in statuts_valides:
        return json_error(f'Statut invalide. Valeurs : {", ".join(statuts_valides)}')

    cand.status  = nouveau_statut
    cand.replied = nouveau_statut in ['accepted', 'rejected', 'completed']  # Marqué répondu si décision
    cand.save()
    # Envoi de l'email de réponse si body fourni
    reply_body = request.POST.get('reply_body', '').strip()
    reply_to   = request.POST.get('reply_to', '').strip()

    if reply_body and reply_to:
        try:
            subject = request.POST.get('reply_subject', f'Réponse à votre candidature : {cand.offre}')
            send_mail(
                subject        = subject,
                message        = reply_body,
                from_email     = settings.DEFAULT_FROM_EMAIL,
                recipient_list = [reply_to],
                fail_silently  = False,
            )
        except Exception as e:
            # Statut sauvegardé mais email échoué
            return json_ok(
                data    = {'cand': serialize_cand_offre(cand)},
                message = f'Statut mis à jour, mais erreur email : {str(e)}'
            )

    return json_ok(
        data    = {'cand': serialize_cand_formation(cand)},
        message = f'Inscription mise à jour : {nouveau_statut}.'
    )


@admin_required
@require_POST
def ajax_cand_formation_delete(request, pk):
    """Supprime une inscription à une formation."""
    cand = get_object_or_404(CandidatureFormation, pk=pk)
    cand.delete()
    return json_ok(message='Inscription supprimée.')


# =============================================================================
# SECTION 8 — MESSAGERIE
# Correspond à : openViewModal(), markUnread(), sendReply(),
#                sendPrivate(), sendGroup(), sendMsgAdmin() dans le JS
# =============================================================================

@admin_required
@require_POST
def ajax_message_view(request, pk):
    """
    Marque un message comme lu et retourne ses détails.
    Appelé par openViewModal(id) dans le JS quand l'admin clique sur un message.
    Le JS remplit les champs du modal modalView (viewSubject, viewFrom, viewEmail, viewDate, viewBody, viewAttach).
    """

    msg = get_object_or_404(Message, pk=pk)

    if not msg.read:
        msg.read = True  # Marque comme lu (comportement identique au JS : if(!m.read){ m.read=true; })
        msg.save()

    return json_ok(data={'message': serialize_message(msg)})


@admin_required
@require_POST
def ajax_message_unread(request, pk):
    """
    Marque un message comme non lu.
    Appelé par markUnread() dans le JS (bouton "Marquer non lu" dans modalView).
    """

    msg = get_object_or_404(Message, pk=pk)
    msg.read = False  # Remet à non lu (comportement de m.read = false dans le JS)
    msg.save()

    return json_ok(
        data    = {'message': serialize_message(msg)},
        message = 'Message marqué comme non lu.'
    )


@admin_required
@require_POST
def ajax_message_delete(request, pk):
    """
    Supprime un message.
    Appelé par le bouton "Supprimer" (btn-icon danger) dans le tableau messagerie.
    Après suppression, le JS fait MESSAGES = MESSAGES.filter(x => x.id !== id).
    """

    msg = get_object_or_404(Message, pk=pk)
    msg.delete()

    return json_ok(message='Message supprimé.')


@admin_required
@require_POST
def ajax_message_reply(request, pk):
    """
    Envoie une réponse à un message reçu.
    Appelé par sendReply() quand l'admin clique sur "Envoyer" dans modalReply.

    Champs POST (ids HTML du modal) :
      reply_to      → Email destinataire (id="reply_to", readonly, pré-rempli par openReplyModal)
      reply_subject → Sujet              (id="reply_subject", pré-rempli par "Re: " + subject)
      reply_body    → Corps du message   (id="reply_body", pré-rempli avec "Bonjour X,\n\n")
    """

    msg = get_object_or_404(Message, pk=pk)  # Message original auquel on répond

    to      = request.POST.get('reply_to', '').strip()       # id="reply_to" — email de l'expéditeur original
    subject = request.POST.get('reply_subject', '').strip()  # id="reply_subject" — "Re: ..."
    body    = request.POST.get('reply_body', '').strip()     # id="reply_body" — Corps de la réponse

    # ── Validation ─────────────────────────────────────────────────────────
    if not to:
        return json_error('L\'email destinataire est manquant.')

    if not subject:
        return json_error('Le sujet est requis.')

    if not body:
        return json_error('Le message ne peut pas être vide.')

    # ── Envoi de l'email via Django (SMTP configuré dans settings.py) ──────
    try:
        send_mail(
            subject       = subject,                            # Sujet de la réponse
            message       = body,                               # Corps du message
            from_email    = settings.DEFAULT_FROM_EMAIL,        # Email K-OZONE admin (settings.py)
            recipient_list= [to],                               # Destinataire = expéditeur original
            fail_silently = False,                              # Lève une exception si erreur SMTP
        )
    except Exception as e:
        # En cas d'erreur SMTP, retourne une erreur JSON au lieu de crasher
        return json_error(f'Erreur lors de l\'envoi de l\'email : {str(e)}')

    return json_ok(message=f'Réponse envoyée à {to} !')  # showToast('Réponse envoyée...', 'success')


@admin_required
@require_POST
def ajax_message_prive(request):
    """
    Envoie un message individuel à un utilisateur ou une entreprise.
    Appelé par sendPrivate() quand l'admin clique sur "Envoyer" dans modalPrivate.

    Champs POST (ids HTML du modal) :
      priv_name    → Nom du destinataire   (id="priv_name", required)
      priv_email   → Email du destinataire (id="priv_email", required)
      priv_subject → Sujet                 (id="priv_subject", required)
      priv_body    → Message               (id="priv_body", required)
    """

    name    = request.POST.get('priv_name', '').strip()     # id="priv_name"
    email   = request.POST.get('priv_email', '').strip()    # id="priv_email"
    subject = request.POST.get('priv_subject', '').strip()  # id="priv_subject"
    body    = request.POST.get('priv_body', '').strip()     # id="priv_body"

    # ── Validation (identique à la validation JS : if(!n||!e){ showToast(...,'danger') }) ──
    if not name:
        return json_error('Le nom du destinataire est requis.')

    if not email:
        return json_error('L\'email du destinataire est requis.')

    if '@' not in email:
        return json_error('L\'adresse email est invalide.')

    if not subject:
        return json_error('Le sujet est requis.')

    if not body:
        return json_error('Le message ne peut pas être vide.')

    # ── Envoi email ────────────────────────────────────────────────────────
    try:
        send_mail(
            subject       = subject,
            message       = body,
            from_email    = settings.DEFAULT_FROM_EMAIL,
            recipient_list= [email],
            fail_silently = False,
        )
    except Exception as e:
        return json_error(f'Erreur d\'envoi : {str(e)}')

    return json_ok(message=f'Message envoyé à {name} !')  # Correspond à showToast(`Message envoyé à ${n} !`, 'success')


@admin_required
@require_POST
def ajax_message_groupe(request):
    """
    Envoie un message de groupe à tous les utilisateurs ou entreprises.
    Appelé par sendGroup() depuis modalGroup OU par sendMsgAdmin() depuis modalMsgAdmin.

    Champs POST :
      groupe      → Groupe destinataire (id="msgAdminGroup" : all_users | all_entreprises | all | recruteur | user)
      grp_subject → Sujet               (id="grp_subject" dans modalGroup, id="msgAdmin_subject" dans modalMsgAdmin)
      grp_body    → Corps               (id="grp_body" dans modalGroup, id="msgAdmin_body" dans modalMsgAdmin)

    Pour modalMsgAdmin, les champs ont des noms différents :
      msgAdmin_subject → Sujet
      msgAdmin_body    → Corps
      msgAdmin_to      → Email individuel (si type = user ou entreprise)
      msgAdminGroup    → Groupe (si type = all)
    """

    # Récupère le sujet depuis les deux modals possibles (modalGroup ou modalMsgAdmin)
    subject = (request.POST.get('grp_subject', '')
               or request.POST.get('msgAdmin_subject', '')).strip()

    # Récupère le corps depuis les deux modals
    body    = (request.POST.get('grp_body', '')
               or request.POST.get('msgAdmin_body', '')).strip()

    # Groupe destinataire (depuis modalMsgAdmin → id="msgAdminGroup")
    groupe  = request.POST.get('msgAdminGroup', 'all_users').strip()

    # Email individuel (depuis modalMsgAdmin si type = user ou entreprise)
    email_individuel = request.POST.get('msgAdmin_to', '').strip()

    # ── Validation ─────────────────────────────────────────────────────────
    if not subject:
        return json_error('Le sujet est requis.')  # Correspond à : if(!s){ showToast('Veuillez saisir un sujet','danger') }

    if not body:
        return json_error('Le message ne peut pas être vide.')

    # ── Construction de la liste des destinataires selon le groupe ──────────
    if email_individuel:
        # Envoi individuel depuis modalMsgAdmin (type = user ou entreprise sélectionné)
        destinataires = [email_individuel]

    elif groupe == 'all_users':
        # Tous les utilisateurs (hors admin)
        destinataires = list(
            User.objects.exclude(role='admin').values_list('email', flat=True)
        )

    elif groupe == 'all_entreprises':
        # Toutes les entreprises vérifiées
        destinataires = list(
            Entreprise.objects.filter(status='verified').values_list('email', flat=True)
        )

    elif groupe == 'all':
        # Tout le monde : utilisateurs + entreprises
        emails_users = list(User.objects.exclude(role='admin').values_list('email', flat=True))
        emails_ents  = list(Entreprise.objects.filter(status='verified').values_list('email', flat=True))
        destinataires = emails_users + emails_ents

    else:
        # Filtre par rôle spécifique (ex: 'recruteur', 'user')
        destinataires = list(
            User.objects.filter(role=groupe).values_list('email', flat=True)
        )

    if not destinataires:
        return json_error('Aucun destinataire trouvé dans ce groupe.')

    # ── Envoi groupé ───────────────────────────────────────────────────────
    try:
        send_mail(
            subject       = subject,
            message       = body,
            from_email    = settings.DEFAULT_FROM_EMAIL,
            recipient_list= destinataires,                  # Liste de tous les destinataires
            fail_silently = False,
        )
    except Exception as e:
        return json_error(f'Erreur d\'envoi groupé : {str(e)}')

    nb = len(destinataires)
    return json_ok(message=f'Message général envoyé à {nb} destinataire(s) !')  # showToast(...)


# =============================================================================
# SECTION 9 — PARAMÈTRES
# Correspond à la page id="page-parametres" avec ses 3 sections
# =============================================================================

@admin_required
@require_POST
def ajax_parametres_site(request):
    """
    Sauvegarde les informations du site (première card de la page Paramètres).
    Appelé quand l'admin clique sur "Enregistrer" dans la section "Informations du site".

    Champs POST (inputs de la card HTML — pas d'id dans le HTML, utilise name="...") :
      site_name     → Nom du site      (valeur par défaut : "K-OZONE")
      contact_email → Email de contact (valeur par défaut : "contact@k-ozone.com")
      phone         → Téléphone        (valeur par défaut : "+224 620 000 000")
      adresse       → Adresse          (textarea, valeur par défaut : "Conakry, Guinée")

    Note : Le template HTML doit ajouter name="..." aux inputs de cette section.
    """

    site_name     = request.POST.get('site_name', '').strip()      # Nom du site
    contact_email = request.POST.get('contact_email', '').strip()  # Email de contact
    telephone        = request.POST.get('phone', '').strip()          # Téléphone
    adresse       = request.POST.get('adresse', '').strip()        # Adresse (textarea)

    # ── Validation email si fourni ─────────────────────────────────────────
    if contact_email and '@' not in contact_email:
        return json_error('L\'adresse email de contact est invalide.')

    # ── Sauvegarde dans le singleton ParametresSite ────────────────────────
    params, _ = ParametresSite.objects.get_or_create(pk=1)  # Récupère ou crée l'unique enregistrement
    params.site_name     = site_name or params.site_name        # Garde l'ancienne valeur si vide
    params.contact_email = contact_email or params.contact_email
    params.telephone         = telephone or params.telephone
    params.adresse       = adresse or params.adresse
    params.save()  # Persistance

    return json_ok(message='Paramètres du site sauvegardés !')  # showToast('Paramètres sauvegardés !', 'success')


@admin_required
@require_POST
def ajax_parametres_password(request):
    """
    Change le mot de passe de l'administrateur connecté.
    Correspond à la card "Sécurité" dans la page Paramètres.

    Champs POST (inputs de la card HTML) :
      old_pwd     → Mot de passe actuel (input type="password")
      new_pwd     → Nouveau mot de passe (input type="password")
      confirm_pwd → Confirmation        (input type="password")
    """

    old_pwd     = request.POST.get('old_pwd', '').strip()      # Mot de passe actuel
    new_pwd     = request.POST.get('new_pwd', '').strip()      # Nouveau mot de passe
    confirm_pwd = request.POST.get('confirm_pwd', '').strip()  # Confirmation

    # ── Validation : champs obligatoires ──────────────────────────────────
    if not old_pwd:
        return json_error('Veuillez saisir votre mot de passe actuel.')

    if not new_pwd:
        return json_error('Veuillez saisir un nouveau mot de passe.')

    # Vérification de l'ancien mot de passe
    if not request.user.check_password(old_pwd):
        return json_error('Le mot de passe actuel est incorrect.')

    # Validation longueur minimum (6 caractères comme dans le JS du modal admin)
    if len(new_pwd) < 6:
        return json_error('Le nouveau mot de passe doit faire au moins 6 caractères.')

    # Correspondance des deux champs
    if new_pwd != confirm_pwd:
        return json_error('Les mots de passe ne correspondent pas.')

    # ── Changement du mot de passe ─────────────────────────────────────────
    request.user.set_password(new_pwd)   # Hash le nouveau mot de passe
    request.user.save()                  # Sauvegarde en base
    update_session_auth_hash(request, request.user)  # Maintient la session active (pas de déconnexion)

    return json_ok(message='Mot de passe mis à jour avec succès !')


@admin_required
@require_POST
def ajax_parametres_notifs(request):
    """
    Sauvegarde les préférences de notifications (troisième card de la page Paramètres).
    Correspond aux checkboxes de la section "Notifications" dans le HTML.

    Champs POST (checkboxes — présents dans POST si cochés, absents si décochés) :
      notif_messages     → "Nouveaux messages"       (checkbox)
      notif_inscriptions → "Nouvelles inscriptions"  (checkbox)
      notif_securite     → "Alertes de sécurité"     (checkbox)
      notif_rapports     → "Rapports hebdomadaires"  (checkbox)
    """

    # Lecture des checkboxes : présentes dans POST = cochées, absentes = décochées
    notif_messages     = 'notif_messages'     in request.POST  # True si coché
    notif_inscriptions = 'notif_inscriptions' in request.POST  # True si coché
    notif_securite     = 'notif_securite'     in request.POST  # True si coché
    notif_rapports     = 'notif_rapports'     in request.POST  # True si coché

    params, _ = ParametresSite.objects.get_or_create(pk=1)
    params.notif_messages     = notif_messages      # Sauvegarde la préférence
    params.notif_inscriptions = notif_inscriptions
    params.notif_securite     = notif_securite
    params.notif_rapports     = notif_rapports
    params.save()

    return json_ok(message='Préférences de notifications sauvegardées !')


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

@admin_required
def ajax_notifications_list(request):
    """
    Retourne la liste complète des notifications en JSON.
    Appelé par renderNotifications() dans le JS quand l'admin ouvre le panel (cloche topbar).
    Le JS remplit ensuite le div id="notifList" avec les données reçues.

    Retourne :
      {
        success: true,
        notifications: [{id, text, icon, type, time, read}, ...],
        unread_count: 3
      }
    """

    # Récupère les 50 dernières notifications triées par date décroissante
    notifs = Notification.objects.order_by('-created_at')[:50]

    return json_ok(data={
        'notifications': [serialize_notification(n) for n in notifs],   # Liste pour renderNotifications()
        'unread_count':  Notification.objects.filter(read=False).count(),  # Compteur badge id="notifBadge"
    })


@admin_required
@require_POST
def ajax_notification_read(request, pk):
    """
    Marque une notification comme lue.
    Appelé par div.onclick dans renderNotifications() quand l'admin clique sur une notification.
    Correspond à : div.onclick = () => { n.read = true; updateNotifBadge(); renderNotifications(); }

    Retourne le nouveau compteur de non lus pour mettre à jour id="notifBadge".
    """

    notif = get_object_or_404(Notification, pk=pk)
    notif.read = True   # Marque comme lu (équivalent à n.read = true dans le JS)
    notif.save()

    unread_count = Notification.objects.filter(read=False).count()  # Nouveau total non lus

    return json_ok(data={
        'unread_count': unread_count,  # Pour updateNotifBadge() dans le JS
    })


@admin_required
@require_POST
def ajax_notifications_all_read(request):
    """
    Marque toutes les notifications comme lues.
    Appelé par markAllRead() dans le JS (bouton "Tout marquer lu" dans modalNotifications).
    Correspond à : NOTIFICATIONS.forEach(n => n.read = true); updateNotifBadge(); renderNotifications();
    """

    Notification.objects.filter(read=False).update(read=True)  # Mise à jour en masse (efficace)

    return json_ok(data={
        'unread_count': 0,  # Toutes lues → badge = 0
    }, message='Toutes les notifications marquées comme lues.')


@admin_required
@require_POST
def ajax_notifications_clear(request):
    """
    Supprime toutes les notifications.
    Appelé par clearNotifications() dans le JS après confirm('Vider toutes les notifications ?').
    Correspond à : NOTIFICATIONS = []; updateNotifBadge(); renderNotifications();
    """

    Notification.objects.all().delete()  # Suppression totale

    return json_ok(data={
        'unread_count': 0,  # Plus de notifications → badge = 0
    }, message='Notifications effacées.')
=======
    Vue pour afficher le tableau de bord de l'administrateur principal.
    Verifie que l'utilisateur est connecte et recupere ses informations.
    """
    admin_id = request.session.get("admin_id")

    if not admin_id:
        messages.error(request, "Vous devez vous connecter pour acceder au tableau de bord.")
        return redirect("login")

    admin = get_object_or_404(User, id=admin_id)

    entreprises_list = User.objects.filter(role="entreprise").order_by("-date_creation")
    entreprises_paginator = Paginator(entreprises_list, 10)
    entreprises = entreprises_paginator.get_page(request.GET.get("page"))

    newsletter_subscribers = AbonneNewsletter.objects.order_by("-date_abonnement")
    newsletter_paginator = Paginator(newsletter_subscribers, 10)
    newsletter_subscribers_page = newsletter_paginator.get_page(
        request.GET.get("newsletter_page")
    )

    today = timezone.localdate()
    recrutements = DemandeRecrutement.objects.prefetch_related("candidatures")
    recent_candidatures = Candidature.objects.select_related("recrutement")[:8]

    context = {
        "admin": admin,
        "entreprises": entreprises,
        "newsletter_total": newsletter_subscribers.count(),
        "newsletter_subscribers_page": newsletter_subscribers_page,
        "entreprises_toutes": entreprises_list,
        "recrutements": recrutements,
        "recent_candidatures": recent_candidatures,
        "recruitment_total": recrutements.count(),
        "recruitment_open_total": recrutements.filter(
            statut=DemandeRecrutement.STATUS_PUBLISHED,
            date_limite__gte=today,
        ).count(),
        "recruitment_closing_soon_total": recrutements.filter(
            statut=DemandeRecrutement.STATUS_PUBLISHED,
            date_limite__gte=today,
            date_limite__lte=today + timedelta(days=7),
        ).count(),
        "recruitment_application_total": Candidature.objects.count(),
    }

    return render(request, "administrateur/contenu_fixe.html", context)
>>>>>>> developpeur
