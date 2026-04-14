from django.contrib import admin

from .models import Candidature, DemandeRecrutement


@admin.register(DemandeRecrutement)
class DemandeRecrutementAdmin(admin.ModelAdmin):
    list_display = (
        "type_besoin",
        "entreprise",
        "lieu",
        "type_contrat",
        "statut",
        "date_limite",
    )
    list_filter = ("type_contrat", "mode_travail", "statut", "date_limite")
    search_fields = (
        "type_besoin",
        "entreprise",
        "lieu",
        "description_poste",
        "email_contact",
    )


@admin.register(Candidature)
class CandidatureAdmin(admin.ModelAdmin):
    list_display = (
        "nom_affiche",
        "recrutement",
        "email",
        "telephone",
        "statut",
        "date_candidature",
    )
    list_filter = ("statut", "date_candidature", "disponibilite")
    search_fields = (
        "nom_complet",
        "email",
        "telephone",
        "recrutement__type_besoin",
        "recrutement__entreprise",
    )
