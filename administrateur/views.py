from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model

# Importer toutes les vues auth séparées si besoin
from administrateur.views_auth.views_login import *
from administrateur.views_auth.views_register import *
from administrateur.views_auth.views_modifier import *
from administrateur.views_auth.views_mot_de_passe_oubliez import *
from administrateur.views_auth.views_reinitialiser_mot_de_passe import *
from administrateur.views_auth.views_envois_email_global import *
from administrateur.views_auth.views_ajouter_entreprise import *



User = get_user_model()  # ton modèle User personnalisé

def tableau_de_bord(request):
    """
    Vue pour afficher le tableau de bord du super administrateur.
    Vérifie que l'utilisateur est connecté et récupère ses informations.
    """
    admin_id = request.session.get('admin_id')

    # 🔹 Vérifier si le super admin est connecté
    if not admin_id:
        messages.error(request, "Vous devez vous connecter pour accéder au tableau de bord.")
        return redirect('login')

    # 🔹 Récupérer l'utilisateur connecté
    admin = get_object_or_404(User, id=admin_id)

    context = {
        "admin": admin  # pour compatibilité avec les templates
    }

    return render(request, "administrateur/contenu_fixe.html", context)