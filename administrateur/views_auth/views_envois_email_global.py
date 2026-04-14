<<<<<<< HEAD
"""
views_envois_email.py
=====================
Vues Django pour l'envoi de messages :
  - envoyer_message_individuel  → POST /messages/individuel/
  - envoyer_message_global      → POST /messages/global/

Requis dans settings.py :
    EMAIL_BACKEND   = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST      = 'smtp.example.com'
    EMAIL_PORT      = 587
    EMAIL_USE_TLS   = True
    EMAIL_HOST_USER = 'noreply@k-ozone.com'
    EMAIL_HOST_PASSWORD = '<mot-de-passe>'
    DEFAULT_FROM_EMAIL  = 'K-OZONE Admin <noreply@k-ozone.com>'

Requis dans urls.py :
    path('messages/individuel/', views_envois_email.envoyer_message_individuel, name='envoyer_message_individuel'),
    path('messages/global/',     views_envois_email.envoyer_message_global,      name='envoyer_message_global'),
"""

import json
import logging

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import EmailMessage, get_connection
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
=======
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage
from django.shortcuts import redirect
>>>>>>> developpeur

logger = logging.getLogger(__name__)
User = get_user_model()


<<<<<<< HEAD

# ─── TYPE_ENVOI → queryset ──────────────────────────────────────────────────────

# Correspondance entre la valeur du <select> HTML et le filtre DB.
# Adapter le champ `role` selon votre modèle User personnalisé.
TYPE_ENVOI_MAP = {
    "tous":         {},                          # tous les utilisateurs
    "clients":      {"role": "client"},
    "entreprises":  {"role": "entreprise"},
    "actifs":       {"is_active": True},         # utilisateurs actifs seulement
    "recruteurs":   {"role": "recruteur"},
    "candidats":    {"role": "candidat"},
}


from django.contrib import messages
from django.shortcuts import redirect
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

# @require_POST
# @login_required
# @user_passes_test(_is_admin)
def envoyer_message_individuel(request):

    to_name  = request.POST.get("to_name", "").strip()
    to_email = request.POST.get("to_email", "").strip()
    subject  = request.POST.get("subject", "").strip()
    body     = request.POST.get("body", "").strip()
    fichier  = request.FILES.get("file")

    # ─── VALIDATION ───
    if not to_name:
        messages.error(request, "Le nom du destinataire est obligatoire.")
        return redirect(request.META.get("HTTP_REFERER"))

    if not to_email:
        messages.error(request, "L'adresse e-mail est obligatoire.")
        return redirect(request.META.get("HTTP_REFERER"))

    try:
        validate_email(to_email)
    except ValidationError:
        messages.error(request, "Adresse e-mail invalide.")
        return redirect(request.META.get("HTTP_REFERER"))

    if not subject:
        messages.error(request, "Le sujet est obligatoire.")
        return redirect(request.META.get("HTTP_REFERER"))

    if not body:
        messages.error(request, "Le message est obligatoire.")
        return redirect(request.META.get("HTTP_REFERER"))

    # ─── ENVOI ───
    try:
        email = EmailMessage(
            subject=subject,
            body=body,
            to=[to_email],
        )

        if fichier:
            email.attach(fichier.name, fichier.read(), fichier.content_type)

        email.send()

        messages.success(request, f"Message envoyé à {to_name} ({to_email})")

    except Exception as e:
        messages.error(request, f"Erreur lors de l'envoi : {e}")

    return redirect(request.META.get("HTTP_REFERER"))


# ─── VIEW : MESSAGE GLOBAL ─────────────────────────────────────────────────────
from django.contrib import messages
from django.shortcuts import redirect
from django.core.mail import EmailMessage, get_connection
from django.contrib.auth import get_user_model

User = get_user_model()
=======
def envoyer_message_global(request):
    if request.method == "POST":
        type_envoi = request.POST.get("type_envoi")
        sujet = request.POST.get("sujet")
        message = request.POST.get("message")

        if not type_envoi or not sujet or not message:
            messages.error(request, "Tous les champs sauf piece jointe sont obligatoires.")
            return redirect("tableau_de_bord")

        if type_envoi == "tous":
            utilisateurs = User.objects.all()
        elif type_envoi == "clients":
            utilisateurs = User.objects.filter(role="client")
        elif type_envoi == "entreprises":
            utilisateurs = User.objects.filter(role="entreprise")
        else:
            utilisateurs = User.objects.none()

        messages.success(request, f"Le message a ete prepare pour {utilisateurs.count()} utilisateur(s).")
        return redirect("tableau_de_bord")

    return redirect("tableau_de_bord")

>>>>>>> developpeur

TYPE_ENVOI_MAP = {
    "tous": {},
    "actifs": {"is_active": True},
    "recruteurs": {"role": "recruteur"},
    "candidats": {"role": "candidat"},
    "entreprises": {"role": "entreprise"},
    "livreurs": {"role": "livreur"},
}

<<<<<<< HEAD
# @require_POST
# @login_required
# @user_passes_test(_is_admin)
def envoyer_message_global(request):

    type_envoi = request.POST.get("type_envoi", "").strip()
    sujet      = request.POST.get("sujet", "").strip()
    message_txt = request.POST.get("message", "").strip()
    fichier    = request.FILES.get("fichier")

    # ─── VALIDATION ───
    if not type_envoi:
        messages.error(request, "Veuillez sélectionner un groupe.")
        return redirect(request.META.get("HTTP_REFERER", "tableau_de_bord"))

    if type_envoi not in TYPE_ENVOI_MAP:
        messages.error(request, "Type d'envoi invalide.")
        return redirect(request.META.get("HTTP_REFERER", "tableau_de_bord"))

    if not sujet:
        messages.error(request, "Le sujet est obligatoire.")
        return redirect(request.META.get("HTTP_REFERER", "tableau_de_bord"))

    if not message_txt:
        messages.error(request, "Le message est obligatoire.")
        return redirect(request.META.get("HTTP_REFERER", "tableau_de_bord"))

    utilisateurs = User.objects.filter(**TYPE_ENVOI_MAP[type_envoi]).exclude(email="")

    if not utilisateurs.exists():
        messages.error(request, "Aucun utilisateur trouvé.")
        return redirect(request.META.get("HTTP_REFERER", "tableau_de_bord"))

    # ─── ENVOI ───
    nb_ok = 0
    nb_fail = 0

    fichier_data  = fichier.read() if fichier else None
    fichier_nom   = fichier.name if fichier else None
    fichier_type  = fichier.content_type if fichier else None

    try:
        connection = get_connection()
        connection.open()

        for user in utilisateurs:
            try:
                email = EmailMessage(
                    subject=sujet,
                    body=message_txt,
                    to=[user.email],
                    connection=connection,
                )

                if fichier_data:
                    email.attach(fichier_nom, fichier_data, fichier_type)

                email.send()
                nb_ok += 1

            except Exception:
                nb_fail += 1

        connection.close()

    except Exception as e:
        messages.error(request, f"Erreur SMTP : {e}")
        return redirect(request.META.get("HTTP_REFERER", "tableau_de_bord"))

    # ─── RÉSULTAT ───
    if nb_fail == 0:
        messages.success(request, f"{nb_ok} message(s) envoyé(s) avec succès.")
    else:
        messages.warning(request, f"{nb_ok} envoyés, {nb_fail} échoués.")

    return redirect(request.META.get("HTTP_REFERER", "tableau_de_bord"))
=======
        if not to_name or not to_email or not subject or not body:
            messages.error(request, "Tous les champs sauf piece jointe sont obligatoires.")
            return redirect("tableau_de_bord")

        try:
            email = EmailMessage(subject=subject, body=body, to=[to_email])
            if fichier:
                email.attach(fichier.name, fichier.read(), fichier.content_type)
            email.send()
            messages.success(request, f"Le message a ete envoye a {to_name} ({to_email}).")
        except Exception as exc:
            messages.error(request, f"Erreur lors de l'envoi : {exc}")

        return redirect("tableau_de_bord")

    return redirect("tableau_de_bord")
>>>>>>> developpeur
