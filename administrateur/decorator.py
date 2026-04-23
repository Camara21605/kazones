from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test


def est_admin(user):
    """Retourne True si l'utilisateur connecté est staff (administrateur K-OZONE)."""
    return user.is_authenticated and user.is_staff  # is_staff = administrateur dans Django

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