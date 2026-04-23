import os
import re

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.core.validators import validate_email
from django.shortcuts import redirect, render

User = get_user_model()


def register(request):
    errors = {}

    if request.method == "POST":
        prenom = request.POST.get("prenom", "").strip()
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip()
        telephone = request.POST.get("telephone", "").strip()
        password = request.POST.get("password", "").strip()
        confirmation = request.POST.get("confirmation", "").strip()
        photo = request.FILES.get("photo")

        if not prenom:
            errors["prenom"] = "Le prenom est obligatoire"

        if not nom:
            errors["nom"] = "Le nom est obligatoire"

        if not email:
            errors["email"] = "Email obligatoire"
        else:
            try:
                validate_email(email)
                if User.objects.filter(email=email).exists():
                    errors["email"] = "Cet email est deja utilise"
            except ValidationError:
                errors["email"] = "Email invalide"

        if not telephone:
            errors["telephone"] = "Numero obligatoire"
        else:
            if not re.fullmatch(r"\d{9,15}", telephone):
                errors["telephone"] = "Numero invalide (9 a 15 chiffres)"
            elif User.objects.filter(telephone=telephone).exists():
                errors["telephone"] = "Ce numero est deja utilise"

        if not password:
            errors["password"] = "Mot de passe obligatoire"
        elif len(password) < 6:
            errors["password"] = "Minimum 6 caracteres"

        if password != confirmation:
            errors["confirmation"] = "Les mots de passe ne correspondent pas"

        photo_name = None
        if photo:
            if not photo.content_type.startswith("image"):
                errors["photo"] = "Fichier invalide (image uniquement)"
            else:
                fs = FileSystemStorage(location=os.path.join("media", "avatars"))
                filename = fs.save(photo.name, photo)
                photo_name = f"avatars/{filename}"

        if errors:
            return render(
                request,
                "administrateur/register.html",
                {
                    "errors": errors,
                    "prenom": prenom,
                    "nom": nom,
                    "email": email,
                    "telephone": telephone,
                },
            )

        # ✅ CORRECTION — Laisser Django gérer l'upload directement
        # Supprimer tout le bloc FileSystemStorage et passer le fichier directement
        User.objects.create_user(
            prenom=prenom,
            nom=nom,
            email=email,
            telephone=telephone,
            role="admin",
            profil=photo,        # ← passer request.FILES directement, Django gère upload_to='avatars/'
            password=password,
            is_staff=True,
            is_superuser=True,
            is_active=True,
        )


        messages.success(request, "Compte administrateur créé avec succès 🎉")
        return redirect("admin_kozone:login")


    return render(request, "administrateur/register.html")
