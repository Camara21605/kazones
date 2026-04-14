from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from administrateur.models import AbonneNewsletter
from recrutements.models import Candidature, DemandeRecrutement

# Importer toutes les vues auth separees si besoin
from administrateur.views_auth.views_ajouter_entreprise import *
from administrateur.views_auth.views_contact import (
    contact_page,
    newsletter_subscribe,
    traiter_contact,
)
from administrateur.views_auth.views_envois_email_global import *
from administrateur.views_auth.views_login import *
from administrateur.views_auth.views_modifier import *
from administrateur.views_auth.views_mot_de_passe_oubliez import *
from administrateur.views_auth.views_register import *
from administrateur.views_auth.views_reinitialiser_mot_de_passe import *


User = get_user_model()


def tableau_de_bord(request):
    """
    Vue pour afficher le tableau de bord de l'administrateur principal.
    Verifie que l'utilisateur est connecte et recupere ses informations.
    """
    admin_id = request.session.get("admin_id")

    if not admin_id:
        messages.error(request, "Vous devez vous connecter pour acceder au tableau de bord.")
        return redirect("login")

    admin = get_object_or_404(User, id=admin_id)

    entreprises_list = User.objects.filter(role="entreprise").order_by("-date_creation")
    entreprises_paginator = Paginator(entreprises_list, 10)
    entreprises = entreprises_paginator.get_page(request.GET.get("page"))

    newsletter_subscribers = AbonneNewsletter.objects.order_by("-date_abonnement")
    newsletter_paginator = Paginator(newsletter_subscribers, 10)
    newsletter_subscribers_page = newsletter_paginator.get_page(
        request.GET.get("newsletter_page")
    )

    today = timezone.localdate()
    recrutements = DemandeRecrutement.objects.prefetch_related("candidatures")
    recent_candidatures = Candidature.objects.select_related("recrutement")[:8]

    context = {
        "admin": admin,
        "entreprises": entreprises,
        "newsletter_total": newsletter_subscribers.count(),
        "newsletter_subscribers_page": newsletter_subscribers_page,
        "entreprises_toutes": entreprises_list,
        "recrutements": recrutements,
        "recent_candidatures": recent_candidatures,
        "recruitment_total": recrutements.count(),
        "recruitment_open_total": recrutements.filter(
            statut=DemandeRecrutement.STATUS_PUBLISHED,
            date_limite__gte=today,
        ).count(),
        "recruitment_closing_soon_total": recrutements.filter(
            statut=DemandeRecrutement.STATUS_PUBLISHED,
            date_limite__gte=today,
            date_limite__lte=today + timedelta(days=7),
        ).count(),
        "recruitment_application_total": Candidature.objects.count(),
    }

    return render(request, "administrateur/contenu_fixe.html", context)
