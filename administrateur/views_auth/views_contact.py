# administrateur/views_auth/views_contact.py

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.mail import EmailMultiAlternatives
from django.core.validators import validate_email
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from administrateur.models import AbonneNewsletter, MessageContact


def _contact_form_data(fullname, email, phone, objet, message, consent):
    return {
        "fullname": fullname,
        "email": email,
        "phone": phone,
        "objet": objet,
        "message": message,
        "consent": consent,
    }


def contact_page(request):
    """
    Affiche la page de contact et traite le formulaire POST.
    """
    if request.method == "POST":
        return traiter_contact(request)

    return render(request, "pages/contact.html")


def traiter_contact(request):
    """
    Traite la soumission du formulaire de contact.
    """
    fullname = request.POST.get("fullname", "").strip()
    email = request.POST.get("email", "").strip()
    phone = request.POST.get("phone", "").strip()
    objet = request.POST.get("objet", "").strip()
    message = request.POST.get("message", "").strip()
    consent = request.POST.get("consent") == "on"

    form_data = _contact_form_data(fullname, email, phone, objet, message, consent)

    if not fullname or not email or not objet or not message:
        messages.error(request, "Veuillez remplir tous les champs obligatoires.")
        return render(request, "pages/contact.html", {"form_data": form_data})

    if not consent:
        messages.error(request, "Vous devez accepter la politique de confidentialite.")
        return render(request, "pages/contact.html", {"form_data": form_data})

    try:
        MessageContact.objects.create(
            fullname=fullname,
            email=email,
            phone=phone,
            objet=objet,
            message=message,
            consent=consent,
        )

        try:
            html_content = render_to_string(
                "emails/contact_email.html",
                {
                    "fullname": fullname,
                    "email": email,
                    "phone": phone,
                    "objet": objet,
                    "message": message,
                },
            )

            email_message = EmailMultiAlternatives(
                subject=f"Nouveau message de contact - {objet}",
                body="Vous avez recu un nouveau message.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[settings.CONTACT_EMAIL],
            )
            email_message.attach_alternative(html_content, "text/html")
            email_message.send()
        except Exception as exc:
            print(f"Erreur lors de l'envoi de l'email : {exc}")

        messages.success(
            request,
            "Votre message a ete envoye avec succes. Nous vous repondrons dans les 24-48 heures.",
        )
        return redirect("contact")
    except Exception as exc:
        print("ERREUR EXACTE :", str(exc))
        messages.error(request, f"Erreur technique: {exc}")
        return render(request, "pages/contact.html", {"form_data": form_data})


@require_POST
def newsletter_subscribe(request):
    email = request.POST.get("email", "").strip().lower()

    if not email:
        return JsonResponse(
            {"ok": False, "message": "Veuillez renseigner une adresse email."},
            status=400,
        )

    try:
        validate_email(email)
    except ValidationError:
        return JsonResponse(
            {"ok": False, "message": "Veuillez saisir une adresse email valide."},
            status=400,
        )

    existing_subscriber = AbonneNewsletter.objects.filter(email__iexact=email).first()
    if existing_subscriber:
        if existing_subscriber.email != email:
            existing_subscriber.email = email
            existing_subscriber.save(update_fields=["email"])

        return JsonResponse(
            {
                "ok": True,
                "created": False,
                "message": "Cette adresse email est deja abonnee a la newsletter.",
            },
            status=200,
        )

    AbonneNewsletter.objects.create(email=email)
    return JsonResponse(
        {
            "ok": True,
            "created": True,
            "message": "Merci. Votre abonnement a bien ete enregistre.",
        },
        status=201,
    )
