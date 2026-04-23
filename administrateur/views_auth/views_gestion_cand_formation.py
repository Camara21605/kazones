# ─────────────────────────────────────────────────────────────
# DJANGO
# ─────────────────────────────────────────────────────────────
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings

# ─────────────────────────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────────────────────────
from formations.models import InscriptionFormation

# ─────────────────────────────────────────────────────────────
# TES HELPERS
# ─────────────────────────────────────────────────────────────
from administrateur.decorator import admin_required, json_ok, json_error
def serialize_cand_formation(c):
    """
    Convertit un objet InscriptionFormation en dict compatible avec let CAND_FORMATIONS = [{...}] du JS.
    """
    return {
        'id':          c.id,                    # Identifiant
        'name':        c.nom_complet,                  # Nom du candidat
        'email':       c.email,                 # Email
        'phone':       c.telephone or '',           # Téléphone
        'formation':   c.formation.titre,             # Titre de la formation (colonne "Formation")
        'formationId': c.formation_id,      # ID de la formation (pour le filtre id="candFormFormation")
        'date':        str(c.date_inscription),             # Date d'inscription
        'status':      c.status,                # Statut : pending | accepted | rejected | completed
        'replied':     c.replied,               # Badge répondu/en attente
        'motivation':  c.message or '',      # Motivation
        'niveau':      c.niveau or '',          # Niveau : Débutant | Intermédiaire | Avancé
        'ville':       c.ville or '',           # Ville
        'message':     c.message or '',
        'disponibilite':c.disponibilite or ''
    }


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

    cand = get_object_or_404(InscriptionFormation, pk=pk)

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
            subject = request.POST.get('reply_subject', f'Réponse à votre inscription : {cand.formation.titre}')  # ✅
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
                data = {'cand': serialize_cand_formation(cand)},   # ✅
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
    cand = get_object_or_404(InscriptionFormation, pk=pk)
    cand.delete()
    return json_ok(message='Inscription supprimée.')



# ─────────────────────────────────────────────────────────────
# DJANGO
# ─────────────────────────────────────────────────────────────
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings

# ─────────────────────────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────────────────────────
from recrutements.models import Candidature

# ─────────────────────────────────────────────────────────────
# TES HELPERS
# ─────────────────────────────────────────────────────────────
from administrateur.decorator import admin_required, json_ok, json_error

def serialize_cand_offre(c):
    return {
        'id':      c.id,
        'name':    c.nom_complet,
        'email':   c.email,
        'phone':   c.telephone or '',
        'offre':   c.recrutement.titre if c.recrutement else '',
        'offreId': c.recrutement_id,
        'date':    c.date_candidature.strftime('%Y-%m-%dT%H:%M'),
        'status':  c.status,
        'replied': c.status in ['retenue', 'rejetee', 'preselection'],
        'cv':      c.cv_fichier.url if c.cv_fichier and c.cv_fichier.name else '',
        'lettre':  c.lettre_motivation or '',
        'age':     c.age or '',
        'ville':   c.ville or '',
    }
# def serialize_cand_offre(c):
#     return {
#         'id':      c.id,
#         'name':    c.nom_complet,
#         'email':   c.email,
#         'phone':   c.telephone or '',
#         'offre':   c.recrutement.titre,         # ← "recrutement" correct ✅
#         'offreId': c.recrutement_id,
#         'date':    str(c.date_candidature),
#         'status':  c.status,                    # ← "status" correct ✅
#         'replied': c.status in ['retenue', 'rejetee', 'preselection'],  # ← champ calculé ✅
#         'cv': c.cv_fichier.url if c.cv_fichier and c.cv_fichier.name else '',
#         'lettre':  c.lettre_motivation or '',
#         'age':     '',
#         'ville':   c.ville or '',
#     }

# =============================================================================
# SECTION 6 — CANDIDATURES OFFRES
# Correspond à : changement de statut (Accepter/Refuser/Entretien) + suppression
# dans les boutons du tableau HTML (renderCandOffres dans le JS)
# =============================================================================
# @admin_required
# @require_POST
# def ajax_cand_offre_statut(request, pk):
#     cand = get_object_or_404(Candidature, pk=pk)

#     nouveau_statut = request.POST.get('status', '').strip()

#     # Statuts cohérents avec le modèle Candidature
#     statuts_valides = ['nouvelle', 'analyse', 'preselection', 'retenue', 'rejetee']
#     if nouveau_statut not in statuts_valides:
#         return json_error(f'Statut invalide. Valeurs : {", ".join(statuts_valides)}')

#     cand.status = nouveau_statut
#     cand.save()

#     reply_body = request.POST.get('reply_body', '').strip()
#     reply_to   = request.POST.get('reply_to', '').strip()

#     if reply_body and reply_to:
#         try:
#             subject = request.POST.get('reply_subject', f'Réponse à votre candidature : {cand.recrutement.titre}')  # ← "recrutement" ✅
#             send_mail(
#                 subject        = subject,
#                 message        = reply_body,
#                 from_email     = settings.DEFAULT_FROM_EMAIL,
#                 recipient_list = [reply_to],
#                 fail_silently  = False,
#             )
#         except Exception as e:
#             return json_ok(
#                 data    = {'cand': serialize_cand_offre(cand)},
#                 message = f'Statut mis à jour, mais erreur email : {str(e)}'
#             )

#     return json_ok(
#         data    = {'cand': serialize_cand_offre(cand)},
#         message = f'Candidature mise à jour : {nouveau_statut}.'
#     )


@admin_required
@require_POST
def ajax_cand_offre_statut(request, pk):
    cand = get_object_or_404(Candidature, pk=pk)

    nouveau_statut = request.POST.get('status', '').strip()

    # Mapping JS → modèle (le JS envoie les valeurs du select rcand_status)
    statut_map = {
        'nouvelle':     'nouvelle',
        'analyse':      'analyse',
        'preselection': 'preselection',
        'retenue':      'retenue',
        'rejetee':      'rejetee',
        # Valeurs alternatives envoyées par applyTemplate()
        'accepted':  'retenue',
        'rejected':  'rejetee',
        'interview': 'preselection',
        'pending':   'nouvelle',
    }

    statut_final = statut_map.get(nouveau_statut)
    if not statut_final:
        return json_error(f'Statut invalide : {nouveau_statut}')

    cand.status = statut_final
    cand.save()

    reply_body = request.POST.get('reply_body', '').strip()
    reply_to   = request.POST.get('reply_to', '').strip()

    if reply_body and reply_to:
        try:
            subject = request.POST.get(
                'reply_subject',
                f'Réponse à votre candidature : {cand.recrutement.titre}'
            )
            send_mail(
                subject=subject,
                message=reply_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[reply_to],
                fail_silently=False,
            )
        except Exception as e:
            return json_ok(
                data={'cand': serialize_cand_offre(cand)},
                message=f'Statut mis à jour, mais erreur email : {str(e)}'
            )

    return json_ok(
        data={'cand': serialize_cand_offre(cand)},
        message=f'Candidature mise à jour !'
    )


@admin_required
@require_POST
def ajax_cand_offre_delete(request, pk):
    """
    Supprime une candidature offre.
    Appelé par le bouton poubelle dans renderCandOffres() du JS.
    """
    cand = get_object_or_404(Candidature, pk=pk)
    cand.delete()
    return json_ok(message='Candidature supprimée.')
