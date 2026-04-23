from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from recrutements.models import Entreprise
from administrateur.decorator import *


def serialize_entreprise(e):
    """Convertit une instance Entreprise en dict JSON-serializable."""
    try:
        nb_offres = e.offres.count()  # fonctionne grâce à related_name="offres" dans Offre
    except Exception:
        nb_offres = 0

    return {
        'id':      e.id,
        'name':    e.name,
        'secteur': e.secteur,
        'email':   e.email,
        'phone':   e.phone   or '',
        'website': e.website or '',
        'city':    e.city    or 'Conakry',
        'size':    e.size    or '1-10',
        'status':  e.status,
        'offres':  nb_offres,
        'desc':    e.desc    or '',
        'date':    str(e.date),
    }


def _nettoyer_website(url):
    """Ajoute https:// si l'URL est saisie sans protocole."""
    if url and not url.startswith(('http://', 'https://')):
        return 'https://' + url
    return url or None


@admin_required
@require_POST
def ajax_entreprise_add(request):
    name    = request.POST.get('ent_name',    '').strip()
    secteur = request.POST.get('ent_secteur', '').strip()
    email   = request.POST.get('ent_email',   '').strip()
    phone   = request.POST.get('ent_phone',   '').strip()
    website = request.POST.get('ent_website', '').strip()
    city    = request.POST.get('ent_city',    'Conakry').strip()
    size    = request.POST.get('ent_size',    '1-10').strip()
    status  = request.POST.get('ent_status',  'pending').strip()
    desc    = request.POST.get('ent_desc',    '').strip()

    # ── Validations ────────────────────────────────────────────
    if not name:
        return json_error("Le nom de l'entreprise est requis.")
    if not email:
        return json_error("L'email professionnel est requis.")
    if '@' not in email:
        return json_error("L'adresse email est invalide.")
    if Entreprise.objects.filter(email=email).exists():
        return json_error(f'Une entreprise avec l\'email "{email}" existe déjà.')
    if status not in ['pending', 'verified', 'suspended']:
        return json_error('Statut invalide.')
    if size not in ['1-10', '11-50', '51-200', '200+']:
        return json_error('Taille invalide.')

    # ── Création ───────────────────────────────────────────────
    entreprise = Entreprise.objects.create(
        name    = name,
        secteur = secteur or 'Technologie',
        email   = email,
        phone   = phone   or None,
        website = _nettoyer_website(website),  # ← correction URL sans https://
        city    = city    or 'Conakry',
        size    = size,
        status  = status,
        desc    = desc    or None,
    )

    return json_ok(
        data    = {'entreprise': serialize_entreprise(entreprise)},
        message = 'Entreprise ajoutée !'
    )


@admin_required
@require_POST
def ajax_entreprise_edit(request, pk):
    entreprise = get_object_or_404(Entreprise, pk=pk)

    name    = request.POST.get('edit_ent_name',    '').strip()
    secteur = request.POST.get('edit_ent_secteur', '').strip()
    email   = request.POST.get('edit_ent_email',   '').strip()
    phone   = request.POST.get('edit_ent_phone',   '').strip()
    website = request.POST.get('edit_ent_website', '').strip()
    city    = request.POST.get('edit_ent_city',    '').strip()
    size    = request.POST.get('edit_ent_size',    '').strip()
    status  = request.POST.get('edit_ent_status',  '').strip()
    desc    = request.POST.get('edit_ent_desc',    '').strip()

    # ── Validations ────────────────────────────────────────────
    if not name:
        return json_error('Le nom est requis.')
    if email and Entreprise.objects.filter(email=email).exclude(pk=pk).exists():
        return json_error(f'L\'email "{email}" est déjà utilisé.')
    if status and status not in ['pending', 'verified', 'suspended']:
        return json_error('Statut invalide.')

    # ── Mise à jour ────────────────────────────────────────────
    entreprise.name    = name
    entreprise.secteur = secteur or entreprise.secteur
    entreprise.email   = email   or entreprise.email
    entreprise.phone   = phone   or entreprise.phone
    entreprise.website = _nettoyer_website(website) if website else entreprise.website
    entreprise.city    = city    or entreprise.city
    entreprise.size    = size    or entreprise.size
    entreprise.status  = status  or entreprise.status
    entreprise.desc    = desc    or entreprise.desc
    entreprise.save()

    return json_ok(
        data    = {'entreprise': serialize_entreprise(entreprise)},
        message = 'Entreprise modifiée !'
    )


@admin_required
@require_POST
def ajax_entreprise_delete(request, pk):
    entreprise = get_object_or_404(Entreprise, pk=pk)
    nom = entreprise.name
    entreprise.delete()
    return json_ok(message=f'Entreprise "{nom}" supprimée.')