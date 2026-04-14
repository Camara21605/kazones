from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import redirect, render

User = get_user_model()


def reinitialiser_mot_de_passe(request):
    """
    Vue pour saisir le code de reinitialisation et definir un nouveau mot de passe.
    """
    if request.method == "POST":
        reset_code = request.POST.get("reset_code", "").strip()
        new_password = request.POST.get("new_password", "").strip()
        confirm_password = request.POST.get("confirm_password", "").strip()

        if not reset_code or not new_password or not confirm_password:
            messages.error(request, "Tous les champs sont obligatoires.")
            return render(
                request,
                "administrateur/verification_code.html",
                {"reset_code": reset_code},
            )

        user = User.objects.filter(reset_code=reset_code).first()
        if not user:
            messages.error(request, "Code de reinitialisation invalide.")
            return render(
                request,
                "administrateur/verification_code.html",
                {"reset_code": reset_code},
            )

        if new_password != confirm_password:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return render(
                request,
                "administrateur/verification_code.html",
                {"reset_code": reset_code},
            )

        if len(new_password) < 6:
            messages.error(request, "Le mot de passe doit contenir au moins 6 caracteres.")
            return render(
                request,
                "administrateur/verification_code.html",
                {"reset_code": reset_code},
            )

        user.set_password(new_password)
        user.reset_code = None
        user.save()

        messages.success(
            request,
            "Mot de passe reinitialise avec succes. Vous pouvez maintenant vous connecter.",
        )
        return redirect("login")

    return render(request, "administrateur/verification_code.html")
