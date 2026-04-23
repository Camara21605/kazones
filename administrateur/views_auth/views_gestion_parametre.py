from django.views.decorators.http import require_POST
from django.contrib.auth import update_session_auth_hash
from administrateur.models import ParametresSite
from administrateur.decorator import admin_required, json_ok, json_error


# ─────────────────────────────────────────────────────────────
# HELPER : récupère ou crée les paramètres (singleton pk=1)
# ─────────────────────────────────────────────────────────────
def get_params():
    params, _ = ParametresSite.objects.get_or_create(pk=1)
    return params


# =============================================================================
# VUE : Sauvegarder les informations du site
# Appelée par saveParamSite() dans le JS
# =============================================================================
@admin_required
@require_POST
def ajax_parametres_site(request):
    site_name     = request.POST.get('site_name', '').strip()
    contact_email = request.POST.get('contact_email', '').strip()
    telephone     = request.POST.get('phone', '').strip()
    adresse       = request.POST.get('adresse', '').strip()

    # Validation email
    if contact_email and '@' not in contact_email:
        return json_error("L'adresse email de contact est invalide.")

    # Validation téléphone (optionnel mais vérifier le format basique)
    if telephone and len(telephone) < 8:
        return json_error('Le numéro de téléphone semble invalide.')

    params = get_params()

    # Mettre à jour seulement les champs fournis
    if site_name:
        params.site_name = site_name
    if contact_email:
        params.contact_email = contact_email
    # Téléphone et adresse peuvent être vides (on les met à jour dans tous les cas)
    params.telephone = telephone
    params.adresse   = adresse if adresse else params.adresse

    params.save()

    return json_ok(
        data={
            'site_name':     params.site_name,
            'contact_email': params.contact_email,
            'telephone':     params.telephone,
            'adresse':       params.adresse,
        },
        message='Paramètres du site sauvegardés avec succès !'
    )


# =============================================================================
# VUE : Changer le mot de passe de l'admin connecté
# Appelée par saveParamPassword() dans le JS
# =============================================================================
@admin_required
@require_POST
def ajax_parametres_password(request):
    old_pwd     = request.POST.get('old_pwd', '').strip()
    new_pwd     = request.POST.get('new_pwd', '').strip()
    confirm_pwd = request.POST.get('confirm_pwd', '').strip()

    # ── Validation complète ────────────────────────────────────────────────
    if not old_pwd:
        return json_error('Veuillez saisir votre mot de passe actuel.')

    if not new_pwd:
        return json_error('Veuillez saisir un nouveau mot de passe.')

    if not confirm_pwd:
        return json_error('Veuillez confirmer le nouveau mot de passe.')

    if not request.user.check_password(old_pwd):
        return json_error('Le mot de passe actuel est incorrect.')

    if len(new_pwd) < 6:
        return json_error('Le nouveau mot de passe doit contenir au moins 6 caractères.')

    if new_pwd == old_pwd:
        return json_error('Le nouveau mot de passe doit être différent de l\'ancien.')

    if new_pwd != confirm_pwd:
        return json_error('Les mots de passe ne correspondent pas.')

    # ── Changement du mot de passe ─────────────────────────────────────────
    request.user.set_password(new_pwd)
    request.user.save()
    update_session_auth_hash(request, request.user)  # Garde la session active

    return json_ok(message='Mot de passe mis à jour avec succès !')


# =============================================================================
# VUE : Sauvegarder les préférences de notifications
# Appelée par saveParamNotifs() dans le JS
# =============================================================================
@admin_required
@require_POST
def ajax_parametres_notifs(request):
    # Les checkboxes HTML envoient 'on' si cochées, rien si décochées
    notif_messages     = request.POST.get('notif_messages', '') == 'on'
    notif_inscriptions = request.POST.get('notif_inscriptions', '') == 'on'
    notif_securite     = request.POST.get('notif_securite', '') == 'on'
    notif_rapports     = request.POST.get('notif_rapports', '') == 'on'

    params = get_params()
    params.notif_messages     = notif_messages
    params.notif_inscriptions = notif_inscriptions
    params.notif_securite     = notif_securite
    params.notif_rapports     = notif_rapports
    params.save()

    return json_ok(
        data={
            'notif_messages':     notif_messages,
            'notif_inscriptions': notif_inscriptions,
            'notif_securite':     notif_securite,
            'notif_rapports':     notif_rapports,
        },
        message='Préférences de notifications sauvegardées !'
    )