# # ─────────────────────────────────────────────────────────────
# # IMPORTS DJANGO
# # ─────────────────────────────────────────────────────────────
# from django.shortcuts import get_object_or_404
# from django.http import JsonResponse
# from django.views.decorators.http import require_POST
# from django.core.mail import send_mail
# from django.conf import settings
# from django.core.mail import EmailMessage

# # ─────────────────────────────────────────────────────────────
# # IMPORTS PROJET (TES FICHIERS)
# # ─────────────────────────────────────────────────────────────
# from administrateur.models import Message, User
# from recrutements.models import Entreprise
# # Décorateurs et helpers (TON fichier decorators.py)

# from administrateur.decorator import *
# def serialize_message(m):
#     return {
#         'id':      m.id,
#         'name':    m.name,        # ✅ clé unique "name" (supprime "nome")
#         'email':   m.email,
#         'subject': m.subject,
#         'body':    m.body,
#         'date':    m.date.strftime('%Y-%m-%dT%H:%M'),  # ✅ format ISO parseable par new Date()
#         'read':    m.read,
#         'attachment': {'name': m.attachment_name, 'url': m.attachment_url}
#                        if m.attachment_name else None,
#     }


# # =============================================================================
# # SECTION 8 — MESSAGERIE
# # Correspond à : openViewModal(), markUnread(), sendReply(),
# #                sendPrivate(), sendGroup(), sendMsgAdmin() dans le JS
# # =============================================================================

# @admin_required
# @require_POST
# def ajax_message_view(request, pk):
#     """
#     Marque un message comme lu et retourne ses détails.
#     Appelé par openViewModal(id) dans le JS quand l'admin clique sur un message.
#     Le JS remplit les champs du modal modalView (viewSubject, viewFrom, viewEmail, viewDate, viewBody, viewAttach).
#     """

#     msg = get_object_or_404(Message, pk=pk)

#     if not msg.read:
#         msg.read = True  # Marque comme lu (comportement identique au JS : if(!m.read){ m.read=true; })
#         msg.save()

#     return json_ok(data={'message': serialize_message(msg)})


# @admin_required
# @require_POST
# def ajax_message_unread(request, pk):
#     """
#     Marque un message comme non lu.
#     Appelé par markUnread() dans le JS (bouton "Marquer non lu" dans modalView).
#     """

#     msg = get_object_or_404(Message, pk=pk)
#     msg.read = False  # Remet à non lu (comportement de m.read = false dans le JS)
#     msg.save()

#     return json_ok(
#         data    = {'message': serialize_message(msg)},
#         message = 'Message marqué comme non lu.'
#     )


# @admin_required
# @require_POST
# def ajax_message_delete(request, pk):
#     """
#     Supprime un message.
#     Appelé par le bouton "Supprimer" (btn-icon danger) dans le tableau messagerie.
#     Après suppression, le JS fait MESSAGES = MESSAGES.filter(x => x.id !== id).
#     """

#     msg = get_object_or_404(Message, pk=pk)
#     msg.delete()

#     return json_ok(message='Message supprimé.')


# @admin_required
# @require_POST
# def ajax_message_reply(request, pk):
#     """
#     Envoie une réponse à un message reçu.
#     Appelé par sendReply() quand l'admin clique sur "Envoyer" dans modalReply.

#     Champs POST (ids HTML du modal) :
#       reply_to      → Email destinataire (id="reply_to", readonly, pré-rempli par openReplyModal)
#       reply_subject → Sujet              (id="reply_subject", pré-rempli par "Re: " + subject)
#       reply_body    → Corps du message   (id="reply_body", pré-rempli avec "Bonjour X,\n\n")
#     """

#     msg = get_object_or_404(Message, pk=pk)  # Message original auquel on répond

#     to      = request.POST.get('reply_to', '').strip()       # id="reply_to" — email de l'expéditeur original
#     subject = request.POST.get('reply_subject', '').strip()  # id="reply_subject" — "Re: ..."
#     body    = request.POST.get('reply_body', '').strip()     # id="reply_body" — Corps de la réponse

#     # ── Validation ─────────────────────────────────────────────────────────
#     if not to:
#         return json_error('L\'email destinataire est manquant.')

#     if not subject:
#         return json_error('Le sujet est requis.')

#     if not body:
#         return json_error('Le message ne peut pas être vide.')

#     # ── Envoi de l'email via Django (SMTP configuré dans settings.py) ──────
#     try:
#         send_mail(
#             subject       = subject,                            # Sujet de la réponse
#             message       = body,                               # Corps du message
#             from_email    = settings.DEFAULT_FROM_EMAIL,        # Email K-OZONE admin (settings.py)
#             recipient_list= [to],                               # Destinataire = expéditeur original
#             fail_silently = False,                              # Lève une exception si erreur SMTP
#         )
#     except Exception as e:
#         # En cas d'erreur SMTP, retourne une erreur JSON au lieu de crasher
#         return json_error(f'Erreur lors de l\'envoi de l\'email : {str(e)}')

#     return json_ok(message=f'Réponse envoyée à {to} !')  # showToast('Réponse envoyée...', 'success')


# @admin_required
# @require_POST
# def ajax_message_prive(request):
#     name    = request.POST.get('priv_name', '').strip()
#     email   = request.POST.get('priv_email', '').strip()
#     subject = request.POST.get('priv_subject', '').strip()
#     body    = request.POST.get('priv_body', '').strip()

#     if not name:
#         return json_error('Le nom du destinataire est requis.')
#     if not email:
#         return json_error("L'email du destinataire est requis.")
#     if '@' not in email:
#         return json_error("L'adresse email est invalide.")
#     if not subject:
#         return json_error('Le sujet est requis.')
#     if not body:
#         return json_error('Le message ne peut pas être vide.')

#     try:
#         EmailMessage(
#             subject=subject,
#             body=body,
#             from_email=settings.DEFAULT_FROM_EMAIL,
#             to=[email],
#         ).send(fail_silently=False)
#     except Exception as e:
#         return json_error(f"Erreur d'envoi : {str(e)}")

#     Message.objects.create(
#         name=name,
#         email=email,
#         subject=subject,
#         body=body,
#     )

#     return json_ok(message=f'Message envoyé à {name} !')


# @admin_required
# @require_POST
# def ajax_message_groupe(request):
#     subject = (request.POST.get('grp_subject', '')
#                or request.POST.get('msgAdmin_subject', '')).strip()
#     body    = (request.POST.get('grp_body', '')
#                or request.POST.get('msgAdmin_body', '')).strip()
#     groupe           = request.POST.get('msgAdminGroup', 'all_users').strip()
#     email_individuel = request.POST.get('msgAdmin_to', '').strip()

#     if not subject:
#         return json_error('Le sujet est requis.')
#     if not body:
#         return json_error('Le message ne peut pas être vide.')

#     # ── Construction des destinataires ────────────────────────────────────
#     if email_individuel:
#         if '@' not in email_individuel:
#             return json_error('Email destinataire invalide.')
#         destinataires = [email_individuel]

#     elif groupe == 'all_users':
#         # Tous les utilisateurs actifs (sans restriction de rôle)
#         destinataires = list(
#             User.objects.filter(is_active=True).values_list('email', flat=True)
#         )

#     elif groupe == 'all_entreprises':
#         destinataires = list(
#             Entreprise.objects.filter(status='verified').values_list('email', flat=True)
#         )

#     elif groupe == 'all':
#         emails_users = list(
#             User.objects.filter(is_active=True).values_list('email', flat=True)
#         )
#         emails_ents = list(
#             Entreprise.objects.filter(status='verified').values_list('email', flat=True)
#         )
#         destinataires = list(set(emails_users + emails_ents))

#     else:
#         destinataires = list(
#             User.objects.filter(role=groupe, is_active=True).values_list('email', flat=True)
#         )

#     if not destinataires:
#         return json_error('Aucun destinataire trouvé. Vérifiez qu\'il y a bien des utilisateurs ou entreprises enregistrés.')

#     # ── Envoi individuel pour protéger la vie privée ───────────────────────
#     errors = 0
#     for dest_email in destinataires:
#         try:
#             EmailMessage(
#                 subject=subject,
#                 body=body,
#                 from_email=settings.DEFAULT_FROM_EMAIL,
#                 to=[dest_email],
#             ).send(fail_silently=False)
#         except Exception:
#             errors += 1

#     nb = len(destinataires)
#     if errors == nb:
#         return json_error(f'Échec total : aucun email envoyé. Vérifiez votre configuration SMTP.')
#     if errors:
#         return json_ok(message=f'Message envoyé à {nb - errors}/{nb} destinataire(s). {errors} échec(s).')
#     return json_ok(message=f'Message envoyé à {nb} destinataire(s) !')


from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.core.mail import send_mail, EmailMessage
from django.conf import settings

from administrateur.models import Message, User, Notification
from recrutements.models import Entreprise
from administrateur.decorator import *


# ─────────────────────────────────────────────────────────────
# SÉRIALISEUR
# ─────────────────────────────────────────────────────────────
def serialize_message(m):
    return {
        'id':      m.id,
        'name':    m.name,
        'email':   m.email,
        'subject': m.subject,
        'body':    m.body,
        'date':    m.date.strftime('%Y-%m-%dT%H:%M'),
        'read':    m.read,
        'attachment': {'name': m.attachment_name, 'url': m.attachment_url}
                      if m.attachment_name else None,
    }


# ─────────────────────────────────────────────────────────────
# HELPER — Créer une notification en base
# ─────────────────────────────────────────────────────────────
def creer_notification(text, icon='bell-fill', type_notif='primary'):
    Notification.objects.create(
        text=text,
        icon=icon,
        type_notification=type_notif,
        time_display="À l'instant",
        read=False,
    )


# ─────────────────────────────────────────────────────────────
# VUE : Marquer message comme lu
# ─────────────────────────────────────────────────────────────
@admin_required
@require_POST
def ajax_message_view(request, pk):
    msg = get_object_or_404(Message, pk=pk)
    if not msg.read:
        msg.read = True
        msg.save()
    return json_ok(data={'message': serialize_message(msg)})


# ─────────────────────────────────────────────────────────────
# VUE : Marquer message comme non lu
# ─────────────────────────────────────────────────────────────
@admin_required
@require_POST
def ajax_message_unread(request, pk):
    msg = get_object_or_404(Message, pk=pk)
    msg.read = False
    msg.save()
    return json_ok(
        data={'message': serialize_message(msg)},
        message='Message marqué comme non lu.'
    )


# ─────────────────────────────────────────────────────────────
# VUE : Supprimer un message
# ─────────────────────────────────────────────────────────────
@admin_required
@require_POST
def ajax_message_delete(request, pk):
    msg = get_object_or_404(Message, pk=pk)
    msg.delete()
    return json_ok(message='Message supprimé.')


# ─────────────────────────────────────────────────────────────
# VUE : Répondre à un message reçu
# ─────────────────────────────────────────────────────────────
@admin_required
@require_POST
def ajax_message_reply(request, pk):
    msg     = get_object_or_404(Message, pk=pk)
    to      = request.POST.get('reply_to', '').strip()
    subject = request.POST.get('reply_subject', '').strip()
    body    = request.POST.get('reply_body', '').strip()

    if not to:
        return json_error("L'email destinataire est manquant.")
    if not subject:
        return json_error('Le sujet est requis.')
    if not body:
        return json_error('Le message ne peut pas être vide.')

    # Enregistrer la notification D'ABORD
    creer_notification(
        f'Réponse envoyée à {msg.name} — {subject[:50]}',
        icon='reply-fill',
        type_notif='success'
    )

    # Envoi email — ne bloque pas si SMTP échoue
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to],
            fail_silently=False,
        )
    except Exception:
        return json_ok(message=f'Réponse enregistrée mais email non envoyé. Vérifiez votre configuration SMTP.')

    return json_ok(message=f'Réponse envoyée à {to} !')


# ─────────────────────────────────────────────────────────────
# VUE : Message individuel (depuis modalPrivate ou modalMsgAdmin)
# ─────────────────────────────────────────────────────────────
@admin_required
@require_POST
def ajax_message_prive(request):
    name    = request.POST.get('priv_name', '').strip()
    email   = request.POST.get('priv_email', '').strip()
    subject = request.POST.get('priv_subject', '').strip()
    body    = request.POST.get('priv_body', '').strip()

    if not name:
        return json_error('Le nom du destinataire est requis.')
    if not email:
        return json_error("L'email du destinataire est requis.")
    if '@' not in email:
        return json_error("L'adresse email est invalide.")
    if not subject:
        return json_error('Le sujet est requis.')
    if not body:
        return json_error('Le message ne peut pas être vide.')

    # ── 1. Enregistrer en base EN PREMIER (avant envoi) ───────────────────
    Message.objects.create(
        name=name,
        email=email,
        subject=subject,
        body=body,
        read=True,  # Message sortant = lu par défaut
    )

    # ── 2. Créer une notification ──────────────────────────────────────────
    creer_notification(
        f'Message envoyé à {name} ({email})',
        icon='envelope-check-fill',
        type_notif='success'
    )

    # ── 3. Envoyer l'email (ne bloque pas si SMTP échoue) ─────────────────
    try:
        EmailMessage(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[email],
        ).send(fail_silently=False)
    except Exception:
        return json_ok(message=f'Message enregistré pour {name} mais email non envoyé. Vérifiez votre SMTP.')

    return json_ok(message=f'Message envoyé à {name} !')


# ─────────────────────────────────────────────────────────────
# VUE : Message général / groupe (depuis modalGroup ou modalMsgAdmin)
# ─────────────────────────────────────────────────────────────
@admin_required
@require_POST
def ajax_message_groupe(request):
    subject = (request.POST.get('grp_subject', '')
               or request.POST.get('msgAdmin_subject', '')).strip()
    body    = (request.POST.get('grp_body', '')
               or request.POST.get('msgAdmin_body', '')).strip()
    groupe           = request.POST.get('msgAdminGroup', 'all_users').strip()
    email_individuel = request.POST.get('msgAdmin_to', '').strip()

    if not subject:
        return json_error('Le sujet est requis.')
    if not body:
        return json_error('Le message ne peut pas être vide.')

    # ── Construction de la liste des destinataires ─────────────────────────
    if email_individuel:
        if '@' not in email_individuel:
            return json_error('Email destinataire invalide.')
        destinataires = [email_individuel]

    elif groupe == 'all_users':
        destinataires = list(
            User.objects.filter(is_active=True).values_list('email', flat=True)
        )

    elif groupe == 'all_entreprises':
        destinataires = list(
            Entreprise.objects.filter(status='verified').values_list('email', flat=True)
        )

    elif groupe == 'all':
        emails_users = list(User.objects.filter(is_active=True).values_list('email', flat=True))
        emails_ents  = list(Entreprise.objects.filter(status='verified').values_list('email', flat=True))
        destinataires = list(set(emails_users + emails_ents))

    else:
        destinataires = list(
            User.objects.filter(role=groupe, is_active=True).values_list('email', flat=True)
        )

    if not destinataires:
        return json_error("Aucun destinataire trouvé. Vérifiez qu'il y a bien des utilisateurs ou entreprises enregistrés.")

    nb = len(destinataires)

    # ── 1. Enregistrer un Message en base POUR chaque destinataire ─────────
    for dest_email in destinataires:
        Message.objects.create(
            name='Admin K-OZONE',
            email=dest_email,
            subject=subject,
            body=body,
            read=True,  # Message sortant
        )

    # ── 2. Créer une notification ──────────────────────────────────────────
    creer_notification(
        f'Message général envoyé à {nb} destinataire(s) — « {subject[:40]} »',
        icon='send-fill',
        type_notif='success'
    )

    # ── 3. Envoyer les emails individuellement ─────────────────────────────
    errors = 0
    for dest_email in destinataires:
        try:
            EmailMessage(
                subject=subject,
                body=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[dest_email],
            ).send(fail_silently=False)
        except Exception:
            errors += 1

    if errors == nb:
        return json_ok(message=f'Messages enregistrés ({nb}) mais aucun email envoyé. Vérifiez votre SMTP.')
    if errors:
        return json_ok(message=f'Message envoyé à {nb - errors}/{nb} destinataire(s). {errors} échec(s).')
    return json_ok(message=f'Message envoyé à {nb} destinataire(s) !')