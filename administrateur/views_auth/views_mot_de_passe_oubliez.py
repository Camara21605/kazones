from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
import random

User = get_user_model()  # ton modèle User personnalisé


def mot_de_passe_oubliez(request):
    if request.method == "POST":
        identifiant = request.POST.get('identifiant', '').strip()

        if not identifiant:
            messages.error(request, "Veuillez saisir votre email ou téléphone.")
            return render(request, 'administrateur/mot_de_passe_oubliez.html', {'identifiant': identifiant})

        # 🔹 Rechercher l'utilisateur par email ou téléphone
        user = None
        try:
            validate_email(identifiant)
            user = User.objects.filter(email=identifiant).first()
        except ValidationError:
            # Si ce n'est pas un email, considérer que c'est un téléphone
            user = User.objects.filter(telephone=identifiant).first()

        if not user:
            messages.error(request, "Aucun compte trouvé avec cet identifiant.")
            return render(request, 'administrateur/mot_de_passe_oubliez.html', {'identifiant': identifiant})

        # 🔹 Générer un code de réinitialisation à 6 chiffres
        reset_code = str(random.randint(100000, 999999))
        user.reset_code = reset_code  # Assure-toi que le champ reset_code existe dans ton modèle
        user.save()

        # 🔹 Envoyer le code par email si l'email existe
        if user.email:
            try:
                send_mail(
                    subject='Réinitialisation de votre mot de passe K-OZONE',
                    message=f"Bonjour {user.nom},\n\nVotre code de réinitialisation est : {reset_code}\n\nNe partagez ce code avec personne.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,  # True si tu veux éviter les erreurs d'envoi
                )
            except Exception as e:
                messages.warning(request, f"Impossible d'envoyer l'email : {e}")

        messages.success(request, "Un code de réinitialisation a été envoyé à votre email.")
        return redirect('reinitialiser_mot_de_passe')  # Page où l'utilisateur saisira le code + nouveau mot de passe

    return render(request, 'administrateur/mot_de_passe_oubliez.html')