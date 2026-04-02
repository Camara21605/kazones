from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.contrib.auth import get_user_model
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
import os
import re

User = get_user_model()  # ton modèle User personnalisé


def modifier_profil(request):
    # 🔹 Vérifier que l'utilisateur est connecté
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, "Vous devez vous connecter pour modifier votre profil.")
        return redirect('login')

    user = User.objects.get(id=user_id)

    # 🔹 Vérifier que c'est bien le super_admin
    if user.role != "super_admin":
        messages.error(request, "Seul le super administrateur peut modifier ce profil.")
        return redirect('login')

    if request.method == "POST":
        # Récupération des données
        nom = request.POST.get('nom', '').strip()
        prenom = request.POST.get('prenom', '').strip()
        email = request.POST.get('email', '').strip()
        telephone = request.POST.get('telephone', '').strip()
        photo = request.FILES.get('photo')

        errors = {}

        # -------------------- Validations --------------------
        if not nom:
            errors['nom'] = "Le nom est obligatoire."

        if not prenom:
            errors['prenom'] = "Le prénom est obligatoire."

        if not email:
            errors['email'] = "L'email est obligatoire."
        else:
            try:
                validate_email(email)
            except ValidationError:
                errors['email'] = "Adresse email invalide."
            else:
                if User.objects.filter(email=email).exclude(id=user.id).exists():
                    errors['email'] = "Un autre compte utilise déjà cet email."

        if not telephone:
            errors['telephone'] = "Le numéro de téléphone est obligatoire."
        else:
            if not re.fullmatch(r'\d{9,15}', telephone):
                errors['telephone'] = "Le téléphone doit contenir 9 à 15 chiffres uniquement."
            elif User.objects.filter(telephone=telephone).exclude(id=user.id).exists():
                errors['telephone'] = "Un autre compte utilise déjà ce numéro."

        # -------------------- Photo --------------------
        if photo:
            if not photo.content_type.startswith('image/'):
                errors['photo'] = "Le fichier doit être une image."
            elif photo.size > 2 * 1024 * 1024:  # 2 Mo
                errors['photo'] = "La photo doit faire moins de 2 Mo."

        if errors:
            return render(request, 'administrateur/contenu_fixe.html', {
                'user': user,
                'errors': errors
            })

        # -------------------- Mise à jour des informations --------------------
        user.nom = nom
        user.prenom = prenom
        user.email = email
        user.telephone = telephone

        # Gestion de la photo
        if photo:
            fs = FileSystemStorage(location=os.path.join('media', 'avatars'))
            # Supprimer l'ancienne photo si elle existe et n'est pas l'image par défaut
            if user.profil and user.profil.name != 'avatars/image1.png' and os.path.exists(user.profil.path):
                os.remove(user.profil.path)
            filename = fs.save(photo.name, photo)
            user.profil = f'avatars/{filename}'

        user.save()

        # 🔹 Mise à jour des sessions
        request.session['user_nom'] = user.nom
        request.session['user_prenom'] = user.prenom
        request.session['user_email'] = user.email
        request.session['user_telephone'] = user.telephone
        request.session['user_profil'] = user.profil.url if user.profil else '/static/images/default_avatar.png'

        messages.success(request, "Profil mis à jour avec succès !")
        return redirect('tableau_de_bord')

    # GET : afficher le formulaire avec les données existantes
    return render(request, 'administrateur/contenu_fixe.html', {
        'user': user,
        'errors': {}
    })