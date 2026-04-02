from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import get_user_model

User = get_user_model()

def envoyer_message_global(request):
    if request.method == "POST":
        type_envoi = request.POST.get("type_envoi")
        sujet = request.POST.get("sujet")
        message = request.POST.get("message")
        fichier = request.FILES.get("fichier")

        # Vérification simple
        if not type_envoi or not sujet or not message:
            messages.error(request, "Tous les champs sauf pièce jointe sont obligatoires.")
            return redirect('tableau_de_bord')  # redirect vers le dashboard existant

        # Récupérer les utilisateurs selon le type
        if type_envoi == "tous":
            utilisateurs = User.objects.all()
        elif type_envoi == "clients":
            utilisateurs = User.objects.filter(role="client")
        elif type_envoi == "entreprises":
            utilisateurs = User.objects.filter(role="entreprise")
        elif type_envoi == "livreurs":
            utilisateurs = User.objects.filter(role="livreur")
        else:
            utilisateurs = []

        # Ici tu peux envoyer un email ou enregistrer le message dans la base
        for u in utilisateurs:
            # Exemple : stocker dans la DB (si tu as un modèle Message)
            pass
            # ou envoyer email avec Django EmailBackend

        messages.success(request, f"Le message a été envoyé à {utilisateurs.count()} utilisateur(s).")
        return redirect('tableau_de_bord')  # <-- nom correct

    # Si GET ou autre méthode
    return redirect('tableau_de_bord')



    #envois de message individiel 
    from django.shortcuts import redirect, render
from django.contrib import messages
from django.core.mail import EmailMessage
from django.contrib.auth import get_user_model

User = get_user_model()

def envoyer_message_individuel(request):
    if request.method == "POST":
        to_name = request.POST.get("to_name")
        to_email = request.POST.get("to_email")
        subject = request.POST.get("subject")
        body = request.POST.get("body")
        fichier = request.FILES.get("file")

        # Vérification simple
        if not to_name or not to_email or not subject or not body:
            return render(request, "administrateur/contenu_fixe.html", {
                "private_error": "Tous les champs sauf pièce jointe sont obligatoires."
            })

        try:
            email = EmailMessage(
                subject=subject,
                body=body,
                to=[to_email],
            )
            if fichier:
                email.attach(fichier.name, fichier.read(), fichier.content_type)
            email.send()

            return render(request, "administrateur/contenu_fixe.html", {
                "private_message": f"Le message a été envoyé à {to_name} ({to_email})."
            })

        except Exception as e:
            return render(request, "administrateur/contenu_fixe.html", {
                "private_error": f"Erreur lors de l'envoi : {str(e)}"
            })

    return redirect('tableau_de_bord')