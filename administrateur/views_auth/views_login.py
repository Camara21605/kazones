# ✅ APRÈS — Ajouter auth.login() pour que Django reconnaisse l'utilisateur
from django.contrib.auth import get_user_model, login as auth_login, authenticate
from django.db.models import Q
from django.shortcuts import redirect, render

User = get_user_model()

def login(request):
    login_error = None

    if request.method == "POST":
        identifiant = request.POST.get("identifiant", "").strip()
        password    = request.POST.get("password", "").strip()

        if not identifiant or not password:
            login_error = "Tous les champs sont obligatoires."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        # Recherche par email OU téléphone
        user = User.objects.filter(Q(email=identifiant) | Q(telephone=identifiant)).first()

        if not user or not user.check_password(password):
            login_error = "Identifiant ou mot de passe incorrect."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        if user.role != "admin":
            login_error = "Seul l'administrateur principal peut se connecter ici."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        if not user.is_active:
            login_error = "Ce compte administrateur est désactivé."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        # ✅ LIGNE CLÉ — Connecte l'utilisateur dans le système Django
        # Sans cette ligne, request.user reste AnonymousUser partout
        # Ajoute cette ligne juste avant auth_login()
        user.backend = 'django.contrib.auth.backends.ModelBackend'
        auth_login(request, user)

        # Tu peux garder les données session en complément (pour affichage rapide)
        request.session["admin_profil"] = (
            user.profil.url if user.profil else "/static/administrateur/images/image1.jpg"
        )

        return redirect('admin_kozone:tableau_de_bord')

    return render(request, "administrateur/login.html", {"login_error": login_error})


def deconnexion(request):
    from django.contrib.auth import logout as auth_logout
    # ✅ Déconnexion propre Django (vide session + request.user)
    auth_logout(request)
    return redirect("admin_kozone:login")