# ─────────────────────────────────────────────────────────────
# DJANGO
# ─────────────────────────────────────────────────────────────
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.utils.text import slugify

# ─────────────────────────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────────────────────────
from formations.models import Formation, CategorieFormation

# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────
from administrateur.decorator import admin_required, json_ok, json_error


def serialize_formation(f):
    """
    Convertit un objet Formation en dict compatible avec let FORMATIONS = [{...}] du JS.

    Champs retournés :
      id         → identifiant PK
      title      → f.titre
      cat        → f.categorie.nom  (ForeignKey → CategorieFormation)
      cat_id     → f.categorie.id
      dur        → f.duree
      modalite   → f.modalite       (Présentiel | En ligne | Hybride)
      niveau     → f.niveau         (Débutant | Intermédiaire | Avancé)
      price      → f.prix (string)
      desc       → f.description
      image      → URL de l'image ou ''
      is_active  → f.is_active
      statut     → f.statut_publication
      students   → f.students
      completed  → f.completed
      slug       → f.slug
      created    → f.date_creation (ISO 8601)
    """
    return {
        'id':        f.id,
        'title':     f.titre,
        'cat':       f.categorie.nom,
        'cat_id':    f.categorie.id,
        'dur':       f.duree or '',
        'modalite':  f.modalite or '',
        'niveau':    f.niveau or '',
        'price':     str(f.prix) if f.prix else '',
        'desc':      f.description or '',
        'image':     f.image.url if f.image else '',
        'is_active': f.is_active,
        'statut':    f.statut_publication,
        'students':  f.students,
        'completed': f.completed,
        'slug':      f.slug,
        'created':   f.date_creation.isoformat() if f.date_creation else '',
    }


# =============================================================================
# SECTION — FORMATIONS
# Endpoints AJAX appelés par le JS du template :
#   addFormation()   → POST /ajax/formations/add/
#   saveFormation()  → POST /ajax/formations/<id>/edit/
#   delFormation(id) → POST /ajax/formations/<id>/delete/
# =============================================================================


@admin_required
@require_POST
def ajax_formation_add(request):
    """
    Crée une nouvelle Formation.

    Champs POST attendus (ids HTML du modal #modalAddFormation) :
      form_title    → titre             (input, required)
      form_cat      → categorie.nom     (select : Technologie | Gestion | Langues | Finance)
      form_dur      → duree             (input,  ex: "3 mois")
      form_modalite → modalite          (select : Présentiel | En ligne | Hybride)
      form_niveau   → niveau            (select : Débutant | Intermédiaire | Avancé)
      form_price    → prix              (input,  ex: "500000")
      form_desc     → description       (textarea, required)
      form_image    → image             (fichier, optionnel)
      form_active   → is_active         (checkbox, "on" | absent)
      form_statut   → statut_publication(checkbox, "on" | absent)
    """

    titre        = request.POST.get('form_title',    '').strip()
    categorie    = request.POST.get('form_cat',      '').strip()
    duree        = request.POST.get('form_dur',      '').strip()
    modalite     = request.POST.get('form_modalite', 'Présentiel').strip()
    niveau       = request.POST.get('form_niveau',   '').strip()
    prix_raw     = request.POST.get('form_price',    '').strip()
    description  = request.POST.get('form_desc',     '').strip()
    image        = request.FILES.get('form_image',   None)
    is_active    = request.POST.get('form_active',   'on') == 'on'
    statut_pub   = request.POST.get('form_statut',   'on') == 'on'

    # ── Validation ────────────────────────────────────────────────────────
    if not titre:
        return json_error('Le titre de la formation est requis.')
    if not description:
        return json_error('La description est requise.')

    # Nettoyage du prix (supprime les espaces et caractères non numériques éventuels)
    prix = None
    if prix_raw:
        prix_clean = prix_raw.replace(' ', '').replace('\u202f', '').replace(',', '.')
        try:
            prix = float(prix_clean)
        except ValueError:
            return json_error('Le prix doit être un nombre valide (ex: 500000).')

    # Validation modalite
    modalites_valides = [c[0] for c in Formation.MODALITE_CHOICES]
    if modalite and modalite not in modalites_valides:
        return json_error(f'Modalité invalide. Choisissez parmi : {", ".join(modalites_valides)}.')

    # Validation niveau
    niveaux_valides = [c[0] for c in Formation.NIVEAU_CHOICES]
    if niveau and niveau not in niveaux_valides:
        return json_error(f'Niveau invalide. Choisissez parmi : {", ".join(niveaux_valides)}.')

    # ── Catégorie (ForeignKey) ────────────────────────────────────────────
    cat_obj, _ = CategorieFormation.objects.get_or_create(nom=categorie or 'Technologie')

    # ── Création ──────────────────────────────────────────────────────────
    formation = Formation(
        titre               = titre,
        categorie           = cat_obj,
        duree               = duree,
        modalite            = modalite,
        niveau              = niveau,
        prix                = prix,
        description         = description,
        is_active           = is_active,
        statut_publication  = statut_pub,
        students            = 0,
        completed           = False,
    )
    if image:
        formation.image = image

    formation.save()  # le slug est généré automatiquement par Formation.save()

    return json_ok(
        data    = {'formation': serialize_formation(formation)},
        message = 'Formation publiée avec succès !'
    )


@admin_required
@require_POST
def ajax_formation_edit(request, pk):
    """
    Modifie une Formation existante.

    Champs POST attendus (ids HTML du modal #modalEditFormation) :
      edit_form_title    → titre
      edit_form_cat      → categorie.nom
      edit_form_dur      → duree
      edit_form_modalite → modalite
      edit_form_niveau   → niveau
      edit_form_price    → prix
      edit_form_desc     → description
      edit_form_image    → image (fichier, optionnel)
      edit_form_active   → is_active  (checkbox)
      edit_form_statut   → statut_publication (checkbox)
    """

    formation = get_object_or_404(Formation, pk=pk)

    titre        = request.POST.get('edit_form_title',    '').strip()
    categorie    = request.POST.get('edit_form_cat',      '').strip()
    duree        = request.POST.get('edit_form_dur',      '').strip()
    modalite     = request.POST.get('edit_form_modalite', '').strip()
    niveau       = request.POST.get('edit_form_niveau',   '').strip()
    prix_raw     = request.POST.get('edit_form_price',    '').strip()
    description  = request.POST.get('edit_form_desc',     '').strip()
    image        = request.FILES.get('edit_form_image',   None)

    # Les checkboxes ne sont présents dans POST que si cochés
    is_active  = 'edit_form_active'  in request.POST
    statut_pub = 'edit_form_statut'  in request.POST

    # ── Validation ────────────────────────────────────────────────────────
    if not titre:
        return json_error('Le titre est requis.')
    if not description:
        return json_error('La description est requise.')

    prix = formation.prix  # valeur actuelle par défaut
    if prix_raw:
        prix_clean = prix_raw.replace(' ', '').replace('\u202f', '').replace(',', '.')
        try:
            prix = float(prix_clean)
        except ValueError:
            return json_error('Le prix doit être un nombre valide.')

    modalites_valides = [c[0] for c in Formation.MODALITE_CHOICES]
    if modalite and modalite not in modalites_valides:
        return json_error(f'Modalité invalide. Choisissez parmi : {", ".join(modalites_valides)}.')

    niveaux_valides = [c[0] for c in Formation.NIVEAU_CHOICES]
    if niveau and niveau not in niveaux_valides:
        return json_error(f'Niveau invalide. Choisissez parmi : {", ".join(niveaux_valides)}.')

    # ── Mise à jour ───────────────────────────────────────────────────────
    formation.titre       = titre
    formation.duree       = duree or formation.duree
    formation.description = description
    formation.prix        = prix
    formation.is_active   = is_active
    formation.statut_publication = statut_pub

    if categorie:
        cat_obj, _ = CategorieFormation.objects.get_or_create(nom=categorie)
        formation.categorie = cat_obj

    if modalite:
        formation.modalite = modalite

    if niveau:
        formation.niveau = niveau

    if image:
        formation.image = image

    formation.save()

    return json_ok(
        data    = {'formation': serialize_formation(formation)},
        message = 'Formation modifiée avec succès !'
    )


@admin_required
@require_POST
def ajax_formation_delete(request, pk):
    """
    Supprime une Formation.
    Appelé par delFormation(id) dans le JS après confirm().
    """

    formation = get_object_or_404(Formation, pk=pk)
    titre = formation.titre
    formation.delete()

    return json_ok(message=f'Formation « {titre} » supprimée.')