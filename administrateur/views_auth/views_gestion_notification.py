# ─────────────────────────────────────────────────────────
# IMPORTS DJANGO DE BASE
# ─────────────────────────────────────────────────────────
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.conf import settings

# ─────────────────────────────────────────────────────────
# AUTH / PROTECTION DES VUES
# ─────────────────────────────────────────────────────────
from django.contrib.auth.decorators import login_required, user_passes_test

# ─────────────────────────────────────────────────────────
# ENVOI D'EMAIL (si utilisé ailleurs dans ton fichier global)
# ─────────────────────────────────────────────────────────
from django.core.mail import send_mail

# ─────────────────────────────────────────────────────────
# MODELES
# ─────────────────────────────────────────────────────────
from administrateur.models import Notification

# ─────────────────────────────────────────────────────────
# TES DECORATORS PERSONNALISÉS
# (important si admin_required est dans un autre fichier)
# ─────────────────────────────────────────────────────────
from administrateur.decorator import admin_required, json_ok, json_error


def serialize_notification(n):
    """
    Convertit un objet Notification en dict compatible avec let NOTIFICATIONS = [{...}] du JS.
    Champs : id, text, icon, type, time, read
    """
    return {
        'id':   n.id,               # Identifiant (utilisé par notification_mark_read)
        'text': n.text,             # Texte de la notification (affiché dans le panel)
        'icon': n.icon,             # Icône Bootstrap Icons ex: "envelope-fill"
        'type': n.type_notification,             # Type couleur : primary | success | warning | danger
        'time': n.time_display,     # Texte d'heure ex: "Il y a 5 min" (affiché sous le texte)
        'read': n.read,             # True → fond transparent | False → fond bleu clair
    }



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