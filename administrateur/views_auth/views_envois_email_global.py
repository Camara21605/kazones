from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage
from django.shortcuts import redirect

User = get_user_model()


def envoyer_message_global(request):
    if request.method == "POST":
        type_envoi = request.POST.get("type_envoi")
        sujet = request.POST.get("sujet")
        message = request.POST.get("message")

        if not type_envoi or not sujet or not message:
            messages.error(request, "Tous les champs sauf piece jointe sont obligatoires.")
            return redirect("tableau_de_bord")

        if type_envoi == "tous":
            utilisateurs = User.objects.all()
        elif type_envoi == "clients":
            utilisateurs = User.objects.filter(role="client")
        elif type_envoi == "entreprises":
            utilisateurs = User.objects.filter(role="entreprise")
        else:
            utilisateurs = User.objects.none()

        messages.success(request, f"Le message a ete prepare pour {utilisateurs.count()} utilisateur(s).")
        return redirect("tableau_de_bord")

    return redirect("tableau_de_bord")


def envoyer_message_individuel(request):
    if request.method == "POST":
        to_name = request.POST.get("to_name")
        to_email = request.POST.get("to_email")
        subject = request.POST.get("subject")
        body = request.POST.get("body")
        fichier = request.FILES.get("file")

        if not to_name or not to_email or not subject or not body:
            messages.error(request, "Tous les champs sauf piece jointe sont obligatoires.")
            return redirect("tableau_de_bord")

        try:
            email = EmailMessage(subject=subject, body=body, to=[to_email])
            if fichier:
                email.attach(fichier.name, fichier.read(), fichier.content_type)
            email.send()
            messages.success(request, f"Le message a ete envoye a {to_name} ({to_email}).")
        except Exception as exc:
            messages.error(request, f"Erreur lors de l'envoi : {exc}")

        return redirect("tableau_de_bord")

    return redirect("tableau_de_bord")
