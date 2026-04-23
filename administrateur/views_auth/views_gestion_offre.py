from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from recrutements.models import Offre, Entreprise
from administrateur.decorator import *


def serialize_offre(o):
    return {
        'id':               o.id,
        'title':            o.titre,
        'company':          o.entreprise.name,
        'location':         o.localisation,
        'status':           o.status,   # ✅ après fix models.py, retourne bien "pending"/"active"/"closed"
        'date':             str(o.date_creation.date()),
        'salary':           o.salaire or '',
        'desc':             o.description or '',
        'deadline':         str(o.date_limite) if o.date_limite else '',
        'contract_type':    o.type_contrat or '',
        'work_mode':        o.mode_travail or '',
        'mission':          o.mission or '',
        'skills':           o.competence_requise or '',
        'requirements':     o.exigence or '',
        'benefits':         o.avantages or '',
        'experience_level': o.niveau_experience or '',
        'positions':        o.nombre_postes,
    }


@admin_required
@require_POST
def ajax_offre_add(request):

    titre         = request.POST.get('off_title',       '').strip()
    entreprise    = request.POST.get('off_company',     '').strip()
    localisation  = request.POST.get('off_loc',         'Conakry, Guinée').strip()
    contrat       = request.POST.get('off_type',        'CDI').strip()
    salaire       = request.POST.get('off_salary',      '').strip()
    date_limite   = request.POST.get('off_deadline',    '').strip()
    description   = request.POST.get('off_desc',        '').strip()
    work_mode     = request.POST.get('off_work_mode',   'sur_site').strip()
    mission       = request.POST.get('off_mission',     '').strip()
    competences   = request.POST.get('off_competences', '').strip()
    exigences     = request.POST.get('off_exigences',   '').strip()
    avantages_v   = request.POST.get('off_avantages',   '').strip()
    experience    = request.POST.get('off_experience',  '').strip()
    nombre_postes = int(request.POST.get('off_postes',  1))  # ✅ converti en int
    image         = request.FILES.get('off_image')

    # --- Validations ---
    if not titre:
        return json_error('Le titre du poste est requis.')
    if not entreprise:
        return json_error("Le nom de l'entreprise est requis.")
    if not description:
        return json_error('La description est requise.')

    modes_valides = ['sur_site', 'distance', 'hybride']
    if work_mode not in modes_valides:
        return json_error('Mode de travail invalide.')

    types_contrat_valides = ['CDI', 'CDD', 'Stage', 'Freelance']
    if contrat not in types_contrat_valides:
        return json_error('Type de contrat invalide.')

    # ✅ Un seul bloc entreprise, propre
    entreprise_obj = Entreprise.objects.filter(name=entreprise).first()
    if not entreprise_obj:
        return json_error("Cette entreprise n'existe pas dans la base de données.")

    # --- Création ---
    offre = Offre.objects.create(
        titre              = titre,
        entreprise         = entreprise_obj,
        localisation       = localisation or 'Conakry, Guinée',
        type_contrat       = contrat,
        salaire            = salaire   or None,
        date_limite        = date_limite or None,
        description        = description,
        status             = Offre.STATUS_PENDING,  # ✅ "pending" cohérent avec JS
        mode_travail       = work_mode,
        mission            = mission,
        competence_requise = competences,
        exigence           = exigences,
        avantages          = avantages_v,
        niveau_experience  = experience,
        nombre_postes      = nombre_postes,
        image              = image or None,
    )

    return json_ok(
        data    = {'offre': serialize_offre(offre)},
        message = 'Offre publiée avec succès !'
    )


@admin_required
@require_POST
def ajax_offre_edit(request, pk):

    offre = get_object_or_404(Offre, pk=pk)

    titre         = request.POST.get('edit_off_title',    '').strip()
    entreprise    = request.POST.get('edit_off_company',  '').strip()
    localisation  = request.POST.get('edit_off_loc',      '').strip()
    contrat       = request.POST.get('edit_off_type',     'CDI').strip()
    salaire       = request.POST.get('edit_off_salary',   '').strip()
    status        = request.POST.get('edit_off_status',   '').strip()
    description   = request.POST.get('edit_off_desc',     '').strip()
    work_mode     = request.POST.get('edit_off_work_mode','').strip()
    mission       = request.POST.get('edit_off_mission',  '').strip()
    competences   = request.POST.get('edit_off_competences', '').strip()
    exigences     = request.POST.get('edit_off_exigences',   '').strip()
    avantages_v   = request.POST.get('edit_off_avantages',   '').strip()
    experience    = request.POST.get('edit_off_experience',  '').strip()
    nombre_postes = request.POST.get('edit_off_postes', '').strip()
    image         = request.FILES.get('edit_off_image')

    if not titre:
        return json_error('Le titre du poste est requis.')
    if not entreprise:
        return json_error("Le nom de l'entreprise est requis.")

    statuts_valides = ['active', 'pending', 'closed']
    if status and status not in statuts_valides:
        return json_error(f'Statut invalide.')

    types_valides = ['CDI', 'CDD', 'Stage', 'Freelance']
    if contrat and contrat not in types_valides:
        return json_error(f'Type de contrat invalide.')

    offre.titre              = titre
    offre.localisation       = localisation       or offre.localisation
    offre.type_contrat       = contrat            or offre.type_contrat
    offre.salaire            = salaire            or None
    offre.status             = status             or offre.status
    offre.description        = description        or offre.description
    offre.mode_travail       = work_mode          or offre.mode_travail
    offre.mission            = mission            or offre.mission
    offre.competence_requise = competences        or offre.competence_requise
    offre.exigence           = exigences          or offre.exigence
    offre.avantages          = avantages_v        or offre.avantages
    offre.niveau_experience  = experience         or offre.niveau_experience

    if nombre_postes:
        offre.nombre_postes = int(nombre_postes)
    if image:
        offre.image = image

    entreprise_obj = Entreprise.objects.filter(name=entreprise).first()
    if entreprise_obj:
        offre.entreprise = entreprise_obj

    offre.save()

    return json_ok(
        data    = {'offre': serialize_offre(offre)},
        message = 'Offre modifiée avec succès !'
    )


@admin_required
@require_POST
def ajax_offre_delete(request, pk):
    offre = get_object_or_404(Offre, pk=pk)
    titre = offre.titre
    offre.delete()
    return json_ok(message=f'Offre "{titre}" supprimée.')