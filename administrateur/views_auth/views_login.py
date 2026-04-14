from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import check_password
from django.db.models import Q
from django.contrib.auth import get_user_model

User = get_user_model()  # ton modèle User personnalisé

def login(request):
    """
    Vue pour connecter uniquement le super admin.
    Affiche les erreurs uniquement liées au formulaire login.
    """
    login_error = None  # Variable pour stocker les erreurs du login uniquement

    if request.method == "POST":
        identifiant = request.POST.get("identifiant", "").strip()
        password = request.POST.get("password", "").strip()

        # 🔹 Vérification des champs
        if not identifiant or not password:
            login_error = "Tous les champs sont obligatoires."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        # 🔹 Recherche utilisateur par email ou téléphone
        user = User.objects.filter(Q(email=identifiant) | Q(telephone=identifiant)).first()
        if not user:
            login_error = "Identifiant ou mot de passe incorrect."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        # 🔹 Vérification du mot de passe
        if not check_password(password, user.password):
            login_error = "Identifiant ou mot de passe incorrect."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        # 🔹 Vérification du rôle super_admin
        if user.role != "super_admin":
            login_error = "Seul le super administrateur peut se connecter ici."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        # 🔹 Stockage des informations dans la session
        request.session['admin_id'] = user.id
        request.session['admin_nom'] = user.nom
        request.session['admin_prenom'] = user.prenom
        request.session['admin_email'] = user.email
        request.session['admin_telephone'] = user.telephone
        request.session['admin_profil'] = user.profil.url if user.profil else '/static/images/default_avatar.png'
        request.session['admin_role'] = user.role

        return redirect('admin_kozone:tableau_de_bord')

    # GET : formulaire vide
    return render(request, "administrateur/login.html", {"login_error": login_error})


def deconnexion(request):
    """
    Déconnecte le super admin.
    """
    request.session.flush()
    return redirect('login')