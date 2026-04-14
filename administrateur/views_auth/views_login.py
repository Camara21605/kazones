from django.contrib.auth import get_user_model
from django.db.models import Q
from django.shortcuts import redirect, render

User = get_user_model()


def login(request):
    """
    Vue pour connecter l'administrateur principal.
    """
    login_error = None

    if request.method == "POST":
        identifiant = request.POST.get("identifiant", "").strip()
        password = request.POST.get("password", "").strip()

        if not identifiant or not password:
            login_error = "Tous les champs sont obligatoires."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        user = User.objects.filter(Q(email=identifiant) | Q(telephone=identifiant)).first()
        if not user or not user.check_password(password):
            login_error = "Identifiant ou mot de passe incorrect."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        if user.role != "admin":
            login_error = "Seul l'administrateur principal peut se connecter ici."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        if not user.is_active:
            login_error = "Ce compte administrateur est desactive."
            return render(request, "administrateur/login.html", {"login_error": login_error})

        request.session["admin_id"] = user.id
        request.session["admin_nom"] = user.nom
        request.session["admin_prenom"] = user.prenom
        request.session["admin_email"] = user.email
        request.session["admin_telephone"] = user.telephone
        request.session["admin_profil"] = (
            user.profil.url if user.profil else "/static/administrateur/images/image1.jpg"
        )
        request.session["admin_role"] = user.role

<<<<<<< HEAD
        return redirect('admin_kozone:tableau_de_bord')
=======
        return redirect("tableau_de_bord")
>>>>>>> developpeur

    return render(request, "administrateur/login.html", {"login_error": login_error})


def deconnexion(request):
    """
    Deconnecte l'administrateur.
    """
    request.session.flush()
    return redirect("login")
