from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from administrateur.models import User

import random
import string


def gestion_entreprises(request):
    """
    View unique qui gere:
    - affichage
    - ajout
    """
    if request.method == "POST" and "ajouter" in request.POST:
        nom = request.POST.get("nom")
        prenom = request.POST.get("prenom")
        email = request.POST.get("email")
        telephone = request.POST.get("telephone")
        profil = request.FILES.get("profil")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email deja utilise.")
            return redirect("tableau_de_bord")

        if User.objects.filter(telephone=telephone).exists():
            messages.error(request, "Telephone deja utilise.")
            return redirect("tableau_de_bord")

        password = "".join(random.choices(string.ascii_letters + string.digits, k=10))

        User.objects.create_user(
            email=email,
            password=password,
            nom=nom,
            prenom=prenom,
            telephone=telephone,
            role="entreprise",
            profil=profil,
            is_active=False,
        )

        messages.success(request, "Entreprise ajoutee avec succes.")
        return redirect("tableau_de_bord")

    return redirect("tableau_de_bord")


def modifier_entreprise(request, user_id):
    entreprise = get_object_or_404(User, id=user_id, role="entreprise")

    if request.method == "POST":
        entreprise.nom = request.POST.get("nom", entreprise.nom)
        entreprise.prenom = request.POST.get("prenom", entreprise.prenom)
        entreprise.email = request.POST.get("email", entreprise.email)
        entreprise.telephone = request.POST.get("telephone", entreprise.telephone)

        if request.FILES.get("profil"):
            entreprise.profil = request.FILES["profil"]

        entreprise.save()
        messages.success(request, "Entreprise modifiee avec succes.")

    return redirect("tableau_de_bord")


def supprimer_entreprise(request, user_id):
    entreprise = get_object_or_404(User, id=user_id, role="entreprise")

    if request.method == "POST":
        entreprise.delete()
        messages.success(request, "Entreprise supprimee.")

    return redirect("tableau_de_bord")
