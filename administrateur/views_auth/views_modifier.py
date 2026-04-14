import os
import re

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.core.validators import validate_email
from django.shortcuts import redirect

User = get_user_model()


def modifier_profil(request):
    admin_id = request.session.get("admin_id")
    if not admin_id:
        messages.error(request, "Vous devez vous connecter pour modifier votre profil.")
        return redirect("login")

    user = User.objects.filter(id=admin_id).first()
    if not user:
        request.session.flush()
        messages.error(request, "La session administrateur est invalide.")
        return redirect("login")

    if user.role != "admin":
        messages.error(request, "Seul l'administrateur principal peut modifier ce profil.")
        return redirect("login")

    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        prenom = request.POST.get("prenom", "").strip()
        email = request.POST.get("email", "").strip()
        telephone = request.POST.get("telephone", "").strip()
        photo = request.FILES.get("photo")

        errors = {}

        if not nom:
            errors["nom"] = "Le nom est obligatoire."

        if not prenom:
            errors["prenom"] = "Le prenom est obligatoire."

        if not email:
            errors["email"] = "L'email est obligatoire."
        else:
            try:
                validate_email(email)
            except ValidationError:
                errors["email"] = "Adresse email invalide."
            else:
                if User.objects.filter(email=email).exclude(id=user.id).exists():
                    errors["email"] = "Un autre compte utilise deja cet email."

        if not telephone:
            errors["telephone"] = "Le numero de telephone est obligatoire."
        else:
            if not re.fullmatch(r"\d{9,15}", telephone):
                errors["telephone"] = "Le telephone doit contenir 9 a 15 chiffres uniquement."
            elif User.objects.filter(telephone=telephone).exclude(id=user.id).exists():
                errors["telephone"] = "Un autre compte utilise deja ce numero."

        if photo:
            if not photo.content_type.startswith("image/"):
                errors["photo"] = "Le fichier doit etre une image."
            elif photo.size > 2 * 1024 * 1024:
                errors["photo"] = "La photo doit faire moins de 2 Mo."

        if errors:
            for error in errors.values():
                messages.error(request, error)
            return redirect("tableau_de_bord")

        user.nom = nom
        user.prenom = prenom
        user.email = email
        user.telephone = telephone

        if photo:
            fs = FileSystemStorage(location=os.path.join("media", "avatars"))
            if (
                user.profil
                and user.profil.name != "avatars/image1.png"
                and hasattr(user.profil, "path")
                and os.path.exists(user.profil.path)
            ):
                os.remove(user.profil.path)
            filename = fs.save(photo.name, photo)
            user.profil = f"avatars/{filename}"

        user.save()

        request.session["admin_nom"] = user.nom
        request.session["admin_prenom"] = user.prenom
        request.session["admin_email"] = user.email
        request.session["admin_telephone"] = user.telephone
        request.session["admin_profil"] = (
            user.profil.url if user.profil else "/static/administrateur/images/image1.jpg"
        )

        messages.success(request, "Profil mis a jour avec succes.")
        return redirect("tableau_de_bord")

    return redirect("tableau_de_bord")
