from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.contrib.auth.hashers import make_password
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
import re
import os

User = get_user_model()  # ton modèle User personnalisé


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

        # =========================
        # 🔍 VALIDATIONS
        # =========================

        if not prenom:
            errors["prenom"] = "Le prénom est obligatoire"

        if not nom:
            errors["nom"] = "Le nom est obligatoire"

        if not email:
            errors["email"] = "Email obligatoire"
        else:
            try:
                validate_email(email)
                if User.objects.filter(email=email).exists():
                    errors["email"] = "Cet email est déjà utilisé"
            except ValidationError:
                errors["email"] = "Email invalide"

        if not telephone:
            errors["telephone"] = "Numéro obligatoire"
        else:
            if not re.fullmatch(r"\d{9,15}", telephone):
                errors["telephone"] = "Numéro invalide (9 à 15 chiffres)"
            elif User.objects.filter(telephone=telephone).exists():
                errors["telephone"] = "Ce numéro est déjà utilisé"

        if not password:
            errors["password"] = "Mot de passe obligatoire"
        elif len(password) < 6:
            errors["password"] = "Minimum 6 caractères"

        if password != confirmation:
            errors["confirmation"] = "Les mots de passe ne correspondent pas"

        # =========================
        # 📸 UPLOAD IMAGE
        # =========================
        photo_name = None
        if photo:
            if not photo.content_type.startswith("image"):
                errors["photo"] = "Fichier invalide (image uniquement)"
            else:
                fs = FileSystemStorage(location=os.path.join("media", "avatars"))
                photo_name = fs.save(photo.name, photo)

        if errors:
            return render(request, "administrateur/register.html", {
                "errors": errors,
                "prenom": prenom,
                "nom": nom,
                "email": email,
                "telephone": telephone
            })

        # =========================
        # ✅ ENREGISTREMENT : SUPER ADMIN PAR DÉFAUT
        # =========================
        user = User.objects.create(
            prenom=prenom,
            nom=nom,
            email=email,
            telephone=telephone,
            role="super_admin",  # ← rôle par défaut
            profil=photo_name,
            password=make_password(password),
            is_staff=True,       # nécessaire pour admin
            is_superuser=True    # nécessaire pour super admin
        )

        messages.success(request, "Compte super administrateur créé avec succès 🎉")
        return redirect("admin_kozone:login")

    return render(request, "administrateur/register.html")