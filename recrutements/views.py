from datetime import timedelta

from django.conf import settings
from django.contrib import messages
<<<<<<< HEAD
from recrutements.models import Offre, Entreprise
=======
from django.core.mail import send_mail
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from administrateur.forms import RetourVisiteurForm

from .forms import CandidatureForm, DemandeRecrutementForm
from .models import Candidature, DemandeRecrutement

PENDING_FEEDBACK_SESSION_KEY = "pending_feedback"
>>>>>>> developpeur


def _jobs_public_queryset():
    return (
        DemandeRecrutement.objects.filter(statut=DemandeRecrutement.STATUS_PUBLISHED)
        .annotate(nombre_candidatures=Count("candidatures"))
        .order_by("-date_publication")
    )


def _job_feedback_payload(request, job):
    feedback_data = request.session.get(PENDING_FEEDBACK_SESSION_KEY)
    if not feedback_data:
        return None

    if feedback_data.get("source_type") != "job":
        return None

    if str(feedback_data.get("source_id")) != str(job.pk):
        return None

    return feedback_data


def _job_detail_context(
    job,
    application_form=None,
    feedback_form=None,
    feedback_prompt=None,
):
    related_jobs = _jobs_public_queryset().exclude(pk=job.pk)
    if job.lieu or job.type_contrat:
        related_jobs = related_jobs.filter(
            Q(lieu__iexact=job.lieu) | Q(type_contrat=job.type_contrat)
        )

    related_jobs = list(related_jobs[:3])
    if len(related_jobs) < 3:
        fallback_ids = [related_job.pk for related_job in related_jobs]
        fallback_jobs = (
            _jobs_public_queryset()
            .exclude(pk=job.pk)
            .exclude(pk__in=fallback_ids)
            .order_by("-date_publication")[: 3 - len(related_jobs)]
        )
        related_jobs.extend(fallback_jobs)

    return {
        "job": job,
        "can_apply": job.est_ouverte,
        "application_form": application_form or CandidatureForm(),
        "related_jobs": related_jobs,
        "application_count": job.candidatures.count(),
        "feedback_form": feedback_form or RetourVisiteurForm(),
        "feedback_prompt": feedback_prompt,
    }


def liste_job(request):
    query = request.GET.get("q", "").strip()
    contrat = request.GET.get("contrat", "").strip()
    mode = request.GET.get("mode", "").strip()
    lieu = request.GET.get("lieu", "").strip()

    jobs = _jobs_public_queryset()
    if query:
        jobs = jobs.filter(
            Q(type_besoin__icontains=query)
            | Q(entreprise__icontains=query)
            | Q(description_poste__icontains=query)
            | Q(competence_requise__icontains=query)
        )
    if contrat:
        jobs = jobs.filter(type_contrat=contrat)
    if mode:
        jobs = jobs.filter(mode_travail=mode)
    if lieu:
        jobs = jobs.filter(lieu__icontains=lieu)

    all_public_jobs = _jobs_public_queryset()
    today = timezone.localdate()

    context = {
        "jobs": jobs,
        "query": query,
        "selected_contrat": contrat,
        "selected_mode": mode,
        "selected_lieu": lieu,
        "contract_choices": DemandeRecrutement.TYPE_CONTRAT_CHOICES,
        "mode_choices": DemandeRecrutement.MODE_TRAVAIL_CHOICES,
        "locations": all_public_jobs.exclude(lieu="").order_by("lieu").values_list(
            "lieu", flat=True
        ).distinct(),
        "jobs_total": all_public_jobs.count(),
        "jobs_ouvertes": all_public_jobs.filter(date_limite__gte=today).count(),
        "jobs_urgent": all_public_jobs.filter(
            date_limite__gte=today,
            date_limite__lte=today + timedelta(days=7),
        ).count(),
    }
    return render(request, "pages/job.html", context)


def detail_job(request, job_id):
    job = get_object_or_404(_jobs_public_queryset(), pk=job_id)
    feedback_prompt = _job_feedback_payload(request, job)
    return render(
        request,
        "recrutements/detail.html",
        _job_detail_context(job, feedback_prompt=feedback_prompt),
    )


def postuler_job(request, job_id):
    job = get_object_or_404(_jobs_public_queryset(), pk=job_id)

    if request.method != "POST":
        return redirect("detail_job", job_id=job.pk)

    if not job.est_ouverte:
        messages.error(
            request,
            "Cette opportunite n'accepte plus de nouvelles candidatures.",
        )
        return redirect("detail_job", job_id=job.pk)

    application_form = CandidatureForm(request.POST, request.FILES)
    if application_form.is_valid():
        email = application_form.cleaned_data["email"]
        if Candidature.objects.filter(recrutement=job, email=email).exists():
            application_form.add_error(
                "email",
                "Une candidature existe deja avec cette adresse email pour cette offre.",
            )
        else:
            candidature = application_form.save(commit=False)
            candidature.recrutement = job
            candidature.email = email
            candidature.save()

            recipient = job.email_contact or settings.CONTACT_EMAIL
            try:
                send_mail(
                    subject=f"Nouvelle candidature - {job.type_besoin}",
                    message=(
                        "Une nouvelle candidature a ete recue.\n\n"
                        f"Poste: {job.type_besoin}\n"
                        f"Entreprise: {job.entreprise}\n"
                        f"Candidat: {candidature.nom_complet}\n"
                        f"Email: {candidature.email}\n"
                        f"Telephone: {candidature.telephone}\n"
                        f"Disponibilite: {candidature.get_disponibilite_display() or 'Non precisee'}\n\n"
                        f"Message:\n{candidature.lettre_motivation or 'Aucun message transmis.'}"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[recipient],
                    fail_silently=False,
                )
            except Exception:
                messages.warning(
                    request,
                    "Votre candidature a ete enregistree, mais la notification email n'a pas pu etre envoyee.",
                )

            messages.success(
                request,
                "Votre candidature a bien ete envoyee. Notre equipe reviendra vers vous rapidement.",
            )
            request.session[PENDING_FEEDBACK_SESSION_KEY] = {
                "source_type": "job",
                "source_id": job.pk,
                "source_title": job.type_besoin,
                "nom_complet": candidature.nom_complet,
                "email": candidature.email,
                "fonction": f"Candidat - {job.type_besoin}",
            }
            request.session.modified = True
            return redirect("detail_job", job_id=job.pk)

    messages.error(
        request,
        "Le formulaire contient des informations a corriger avant l'envoi.",
    )
    return render(
        request,
        "recrutements/detail.html",
        _job_detail_context(
            job,
            application_form=application_form,
            feedback_prompt=_job_feedback_payload(request, job),
        ),
        status=400,
    )


def retour_job(request, job_id):
    job = get_object_or_404(_jobs_public_queryset(), pk=job_id)

    if request.method != "POST":
        return redirect("detail_job", job_id=job.pk)

    feedback_prompt = _job_feedback_payload(request, job)
    if not feedback_prompt:
        messages.error(
            request,
            "Le retour se fait apres l'envoi d'une candidature pour cette offre.",
        )
        return redirect("detail_job", job_id=job.pk)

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
            "Merci pour votre retour. Votre temoignage a bien ete pris en compte.",
        )
        return redirect("detail_job", job_id=job.pk)

    messages.error(
        request,
        "Le retour n'a pas pu etre enregistre. Verifiez la note et le commentaire.",
    )
    return render(
        request,
        "recrutements/detail.html",
        _job_detail_context(
            job,
            feedback_form=feedback_form,
            feedback_prompt=feedback_prompt,
        ),
        status=400,
    )


def ajouter_demande(request):
    if request.method != "POST":
        return redirect("tableau_de_bord")

    if not request.session.get("admin_id"):
        messages.error(
            request,
            "Vous devez etre connecte a l'administration pour publier une offre.",
        )
        return redirect("login")

    form = DemandeRecrutementForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "L'offre a ete publiee avec succes.")
    else:
        messages.error(
            request,
            "Impossible d'enregistrer l'offre. Verifiez les champs du formulaire.",
        )
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)

    return redirect("tableau_de_bord")
