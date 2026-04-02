from django.shortcuts import render,redirect
from django.contrib import messages
from .models import DemandeRecrutement, Entreprise


# Create your views here.
def ajouter_demande(request):
    if request.method == "POST":
        type_besoin = request.POST.get('type_besoin', '').strip()
        description_poste = request.POST.get('description_poste', '').strip()
        mission = request.POST.get('mission', '').strip()
        competence_requise = request.POST.get('competence_requise', '').strip()
        exigence = request.POST.get('exigence', '').strip()
        salaire = request.POST.get('salaire', '').strip()
        type_contrat = request.POST.get('type_contrat', '').strip()
        date_limite = request.POST.get('date_limite')

        # Ici tu peux ajouter la gestion du fichier image si nécessaire
        # image = request.FILES.get('image')

        entreprise = Entreprise.objects.first()  # Ajuste selon la logique de ton site

        DemandeRecrutement.objects.create(
            entreprise=entreprise,
            type_besoin=type_besoin,
            description_poste=description_poste,
            mission=mission,
            competence_requise=competence_requise,
            exigence=exigence,
            salaire=salaire,
            type_contrat=type_contrat,
            date_limite=date_limite,
        )

        messages.success(request, "Offre enregistrée avec succès !")
        return redirect('tableau_de_bord')

    return redirect('tableau_de_bord')