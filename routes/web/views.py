from django.shortcuts import render
from django.utils import timezone

from administrateur.models import RetourVisiteur
from formations.models import Formation
from recrutements.models import DemandeRecrutement


def home(request):
    today = timezone.localdate()
    formations = (
        Formation.objects.filter(is_active=True)
        .select_related("categorie")
        .order_by("-date_creation")[:3]
    )
    opportunities = (
        DemandeRecrutement.objects.filter(
            statut=DemandeRecrutement.STATUS_PUBLISHED,
            date_limite__gte=today,
        )
        .order_by("date_limite", "-date_publication")[:3]
    )
    testimonials = RetourVisiteur.objects.filter(
        statut=RetourVisiteur.STATUS_PUBLISHED
    )[:6]

    context = {
        "formations_preview": formations,
        "opportunities_preview": opportunities,
        "testimonials": testimonials,
        "formations_total": Formation.objects.filter(is_active=True).count(),
        "jobs_total": DemandeRecrutement.objects.filter(
            statut=DemandeRecrutement.STATUS_PUBLISHED
        ).count(),
        "jobs_open_total": DemandeRecrutement.objects.filter(
            statut=DemandeRecrutement.STATUS_PUBLISHED,
            date_limite__gte=today,
        ).count(),
    }
    return render(request, "pages/home.html", context)
