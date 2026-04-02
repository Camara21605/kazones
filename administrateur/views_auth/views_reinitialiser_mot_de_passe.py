from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model

User = get_user_model()  # ton modèle User personnalisé


def reinitialiser_mot_de_passe(request):
    """
    Vue pour saisir le code de réinitialisation et définir un nouveau mot de passe.
    """

    if request.method == "POST":
        reset_code = request.POST.get("reset_code", "").strip()
        new_password = request.POST.get("new_password", "").strip()
        confirm_password = request.POST.get("confirm_password", "").strip()

        # 🔹 Vérifications de base
        if not reset_code or not new_password or not confirm_password:
            messages.error(request, "Tous les champs sont obligatoires.")
            return render(request, "administrateur/reinitialiser_mot_de_passe.html", {
                "reset_code": reset_code
            })

        # 🔹 Vérifier que le code existe dans la base
        user = User.objects.filter(reset_code=reset_code).first()
        if not user:
            messages.error(request, "Code de réinitialisation invalide.")
            return render(request, "administrateur/reinitialiser_mot_de_passe.html", {
                "reset_code": reset_code
            })

        # 🔹 Vérifier la correspondance des mots de passe
        if new_password != confirm_password:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return render(request, "administrateur/reinitialiser_mot_de_passe.html", {
                "reset_code": reset_code
            })

        # 🔹 Vérifier la longueur minimale du mot de passe
        if len(new_password) < 6:
            messages.error(request, "Le mot de passe doit contenir au moins 6 caractères.")
            return render(request, "administrateur/reinitialiser_mot_de_passe.html", {
                "reset_code": reset_code
            })

        # 🔹 Tout est bon : hash du mot de passe et mise à jour
        user.mot_de_passe = make_password(new_password)
        user.reset_code = None  # Supprimer le code après utilisation
        user.save()

        messages.success(request, "Mot de passe réinitialisé avec succès ! Vous pouvez maintenant vous connecter.")
        return redirect("login")

    # GET : afficher le formulaire
    return render(request, "administrateur/reinitialiser_mot_de_passe.html")