# Administrateur/views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from recrutements.models import Offre, Entreprise

def liste_offres(request):
    """
    Affiche la liste des offres et gère le formulaire d'ajout d'offre.
    """

    offres = Offre.objects.all().order_by('-date_creation')
    entreprises = Entreprise.objects.all()

    errors = {}
    old = {}
    open_modal_offre = False  # 🔥 ouverture conditionnelle du modal

    if request.method == "POST" and request.POST.get("form_type") == "offre":
        # =========================
        # RÉCUPÉRATION DES CHAMPS
        # =========================
        old = request.POST.copy()

        titre = request.POST.get('titre', '').strip()
        entreprise_id = request.POST.get('entreprise', '').strip()
        localisation = request.POST.get('localisation', '').strip()
        type_contrat = request.POST.get('type_contrat', '').strip()
        salaire = request.POST.get('salaire', '').strip()
        date_limite = request.POST.get('date_limite', '').strip()
        description = request.POST.get('description', '').strip()
        image = request.FILES.get('image')

        # =========================
        # VALIDATION DES CHAMPS
        # =========================
        if not titre:
            errors['titre'] = "Le titre est obligatoire"

        if not entreprise_id:
            errors['entreprise'] = "Choisissez une entreprise"

        if not description:
            errors['description'] = "La description est obligatoire"

        if not type_contrat:
            errors['type_contrat'] = "Choisissez un type de contrat"

        # =========================
        # VALIDATION ENTREPRISE
        # =========================
        entreprise = None
        if entreprise_id:
            try:
                entreprise = Entreprise.objects.get(id=entreprise_id)
            except Entreprise.DoesNotExist:
                errors['entreprise'] = "Entreprise invalide"

        # =========================
        # SI ERREUR → ON RENVOIE PAGE AVEC MODAL OUVERT
        # =========================
        if errors:
            open_modal_offre = True
            return render(request, 'administrateur/administrateur.html', {
                'offres': offres,
                'entreprises': entreprises,
                'errors': errors,
                'old': old,
                'open_modal_offre': open_modal_offre
            })

        # =========================
        # CRÉATION DE L'OFFRE
        # =========================
        Offre.objects.create(
            titre=titre,
            entreprise=entreprise,
            localisation=localisation or "Conakry, Guinée",
            type_contrat=type_contrat,
            salaire=salaire or None,
            date_limite=date_limite if date_limite else None,
            description=description,
            image=image
        )

        messages.success(request, "✅ Offre ajoutée avec succès")
        return redirect('administrateur:ajouter_offre')  # 🔥 redirection pour éviter le double submit

    # =========================
    # AFFICHAGE NORMAL DE LA PAGE
    # =========================
    return render(request, 'administrateur/administrateur.html', {
        'offres': offres,
        'entreprises': entreprises,
        'errors': errors,
        'old': old,
        'open_modal_offre': open_modal_offre
    })