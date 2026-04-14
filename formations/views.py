from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

from administrateur.forms import RetourVisiteurForm

from .models import Formation, InscriptionFormation

PENDING_FEEDBACK_SESSION_KEY = "pending_feedback"


def _formations_queryset():
    return Formation.objects.select_related("categorie").prefetch_related(
        "objectifs",
        "programmes",
    )


def _formation_feedback_payload(request, formation):
    feedback_data = request.session.get(PENDING_FEEDBACK_SESSION_KEY)
    if not feedback_data:
        return None

    if feedback_data.get("source_type") != "formation":
        return None

    if str(feedback_data.get("source_id")) != str(formation.pk):
        return None

    return feedback_data


def _formation_detail_context(formation, feedback_form=None, feedback_prompt=None):
    return {
        "formation": formation,
        "feedback_form": feedback_form or RetourVisiteurForm(),
        "feedback_prompt": feedback_prompt,
    }


def formations(request):
    formations_qs = (
        _formations_queryset().filter(is_active=True).order_by("-date_creation")
    )
    return render(request, "pages/formation.html", {"formations": formations_qs})


def detail_formation(request, slug):
    formation = get_object_or_404(
        _formations_queryset(),
        slug=slug,
        is_active=True,
    )
    feedback_prompt = _formation_feedback_payload(request, formation)
    return render(
        request,
        "detail.html",
        _formation_detail_context(
            formation,
            feedback_prompt=feedback_prompt,
        ),
    )


def inscription_formation(request, slug):
    formation = get_object_or_404(Formation, slug=slug, is_active=True)

    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip().lower()
        telephone = "".join(request.POST.get("telephone", "").split())
        disponibilite = request.POST.get("disponibilite", "").strip()
        message = request.POST.get("message", "").strip()

        if not nom or not email or not telephone or not disponibilite:
            messages.error(request, "Tous les champs obligatoires doivent etre remplis.")
            return redirect("detail_formation", slug=formation.slug)

        if InscriptionFormation.objects.filter(formation=formation, email=email).exists():
            messages.error(
                request,
                "Une inscription existe deja avec cette adresse email pour cette formation.",
            )
            return redirect("detail_formation", slug=formation.slug)

        if InscriptionFormation.objects.filter(
            formation=formation,
            telephone=telephone,
        ).exists():
            messages.error(
                request,
                "Une inscription existe deja avec ce numero de telephone pour cette formation.",
            )
            return redirect("detail_formation", slug=formation.slug)

        try:
            inscription = InscriptionFormation.objects.create(
                formation=formation,
                nom_complet=nom,
                email=email,
                telephone=telephone,
                disponibilite=disponibilite,
                message=message,
            )
        except IntegrityError:
            messages.error(
                request,
                "Cette inscription existe deja pour cette formation avec cet email ou ce numero de telephone.",
            )
            return redirect("detail_formation", slug=formation.slug)

        try:
            send_mail(
                subject=f"Nouvelle inscription - {formation.titre}",
                message=(
                    "Nouvelle inscription :\n\n"
                    f"Nom: {nom}\n"
                    f"Email: {email}\n"
                    f"Telephone: {telephone}\n"
                    f"Disponibilite: {inscription.get_disponibilite_display()}\n\n"
                    f"Message:\n{message or 'Aucun message renseigne.'}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.CONTACT_EMAIL],
                fail_silently=False,
            )
        except Exception:
            messages.warning(
                request,
                "Inscription enregistree, mais l'email n'a pas pu etre envoye.",
            )

        messages.success(request, "Votre inscription a ete envoyee avec succes.")
        request.session[PENDING_FEEDBACK_SESSION_KEY] = {
            "source_type": "formation",
            "source_id": formation.pk,
            "source_title": formation.titre,
            "nom_complet": inscription.nom_complet,
            "email": inscription.email,
            "fonction": f"Participant formation - {formation.titre}",
        }
        request.session.modified = True
        return redirect("detail_formation", slug=formation.slug)

    return redirect("detail_formation", slug=formation.slug)


def retour_formation(request, slug):
    formation = get_object_or_404(
        _formations_queryset(),
        slug=slug,
        is_active=True,
    )

    if request.method != "POST":
        return redirect("detail_formation", slug=formation.slug)

    feedback_prompt = _formation_feedback_payload(request, formation)
    if not feedback_prompt:
        messages.error(
            request,
            "Le retour se fait apres l'inscription a cette formation.",
        )
        return redirect("detail_formation", slug=formation.slug)

    feedback_form = RetourVisiteurForm(request.POST)
    if feedback_form.is_valid():
        feedback = feedback_form.save(commit=False)
        feedback.nom_complet = feedback_prompt["nom_complet"]
        feedback.email = feedback_prompt["email"]
        feedback.fonction = feedback_prompt["fonction"]
        feedback.save()

        request.session.pop(PENDING_FEEDBACK_SESSION_KEY, None)
        request.session.modified = True
        messages.success(
            request,
            "Merci pour votre retour. Votre temoignage a bien ete enregistre.",
        )
        return redirect("detail_formation", slug=formation.slug)

    messages.error(
        request,
        "Le retour n'a pas pu etre enregistre. Verifiez la note et le commentaire.",
    )
    return render(
        request,
        "detail.html",
        _formation_detail_context(
            formation,
            feedback_form=feedback_form,
            feedback_prompt=feedback_prompt,
        ),
        status=400,
    )
