import re

from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required, user_passes_test

from administrateur.models import (
    User,
    Message,                # Messages reçus   (nome, email, subject, body, date, read, attachment_name, attachment_url)
    Notification,           # Notifications    (text, icon, type, time_display, read, created_at)
    ParametresSite,         # Paramètres       (site_name, contact_email, phone, adresse, notif_messages, notif_inscriptions, notif_securite, notif_rapports)
)
from formations.models import Formation, CategorieFormation, InscriptionFormation, ProgrammeFormation
from recrutements.models import Offre, Candidature, Entreprise
from administrateur.views_auth.views_login import *
from administrateur.decorator import *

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
        'date':   str(u.date_creation.date()),      # Date d'inscription (colonne "Inscrit le")
        'status': 'active' if u.is_active else 'inactive', 
    }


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

    full_name = request.POST.get('edit_user_name', '').strip()
    parts = full_name.split(' ', 1)
    prenom = parts[0]                              # ← ajouter cette ligne
    nom    = parts[1] if len(parts) > 1 else ''   # ← ajouter cette ligne
    email  = request.POST.get('edit_user_email', '').strip()
    role   = request.POST.get('edit_user_role', '').strip()
    status = request.POST.get('edit_user_status', '').strip()

    if not prenom:
        return json_error('Le nom est requis.')

    if not email:
        return json_error('L\'email est requis.')

    if User.objects.filter(email=email).exclude(pk=pk).exists():
        return json_error(f'L\'email "{email}" est déjà utilisé par un autre utilisateur.')

    roles_valides = ['admin', 'secretaire']
    if role and role not in roles_valides:
        return json_error('Rôle invalide. Valeurs acceptées : admin, secretaire.')

    # ── Mise à jour ─────────────────────
    user.prenom = prenom    # ← maintenant ça fonctionne
    user.nom    = nom       # ← idem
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
# SECTION 4 — UTILISATEURS
# Correspond à : addUser(), saveUser(), delUser() dans le JS
# =============================================================================