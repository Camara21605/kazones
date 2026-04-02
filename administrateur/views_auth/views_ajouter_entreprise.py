# administrateur/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib import messages
from administrateur.models import User
import random
import string


def gestion_entreprises(request):
    """
    View unique qui gère :
    - affichage
    - ajout
    - modification
    - suppression
    """

    # =========================
    # 🔥 AJOUT ENTREPRISE
    # =========================
    if request.method == "POST" and "ajouter" in request.POST:

        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom')
        email = request.POST.get('email')
        telephone = request.POST.get('telephone')
        profil = request.FILES.get('profil')

        # Vérifications
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email déjà utilisé ❌")
            return redirect('gestion_entreprises')

        if User.objects.filter(telephone=telephone).exists():
            messages.error(request, "Téléphone déjà utilisé ❌")
            return redirect('gestion_entreprises')

        # Mot de passe automatique (non utilisé)
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=10))

        User.objects.create_user(
            email=email,
            password=password,
            nom=nom,
            prenom=prenom,
            telephone=telephone,
            role='entreprise',
            profil=profil,
            is_active=False
        )

        messages.success(request, "Entreprise ajoutée avec succès ✅")
        return redirect('gestion_entreprises')


    # =========================
    # ✏️ MODIFIER ENTREPRISE
    # =========================
    if request.method == "POST" and "modifier" in request.POST:

        entreprise_id = request.POST.get('entreprise_id')
        entreprise = get_object_or_404(User, id=entreprise_id, role='entreprise')

        entreprise.nom = request.POST.get('nom')
        entreprise.prenom = request.POST.get('prenom')
        entreprise.email = request.POST.get('email')
        entreprise.telephone = request.POST.get('telephone')

        if request.FILES.get('profil'):
            entreprise.profil = request.FILES.get('profil')

        entreprise.save()

        messages.success(request, "Entreprise modifiée avec succès ✏️")
        return redirect('gestion_entreprises')


    # =========================
    # 🗑️ SUPPRESSION
    # =========================
    if request.method == "POST" and "supprimer" in request.POST:

        entreprise_id = request.POST.get('entreprise_id')
        entreprise = get_object_or_404(User, id=entreprise_id, role='entreprise')

        entreprise.delete()

        messages.success(request, "Entreprise supprimée 🗑️")
        return redirect('gestion_entreprises')


    # =========================
    # 📊 AFFICHAGE + PAGINATION
    # =========================
    entreprises_list = User.objects.filter(role='entreprise').order_by('-date_creation')

    paginator = Paginator(entreprises_list, 10)
    page_number = request.GET.get('page')
    entreprises = paginator.get_page(page_number)

    context = {
        'entreprises': entreprises
    }

    return render(request, 'recrutements/contenu/main_entreprise.html', context)