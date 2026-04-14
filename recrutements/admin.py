from django.contrib import admin
from .models import Offre,Entreprise

<<<<<<< HEAD
from django.utils.html import format_html


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    # =========================
    # AFFICHAGE LISTE
    # =========================
    list_display = (
        'image',
        'titre',
        'entreprise',
        'type_contrat',
        'localisation',
        'date_limite',
        'date_creation'
    )

    # =========================
    # FILTRES (TRÈS IMPORTANT)
    # =========================
    list_filter = (
        'type_contrat',
        'localisation',
        'date_creation'
    )

    # =========================
    # RECHERCHE
    # =========================
    search_fields = (
        'titre',
        'entreprise__nom_entreprise',
        'localisation'
    )

    # =========================
    # TRI PAR DÉFAUT
    # =========================
    ordering = ('-date_creation',)

    # =========================
    # CHAMPS CLIQUABLES
    # =========================
    list_display_links = ('titre',)

    # =========================
    # PAGINATION
    # =========================
    list_per_page = 10

    # =========================
    # ORGANISATION DU FORMULAIRE
    # =========================
    fieldsets = (
        ("Informations principales", {
            'fields': ('titre', 'entreprise', 'description')
        }),

        ("Détails de l'offre", {
            'fields': ('localisation', 'type_contrat', 'salaire', 'date_limite')
        }),

        ("Média", {
            'fields': ('image',)
        }),
    )

    # =========================
    # DATE EN LECTURE SEULE
    # =========================
    readonly_fields = ('date_creation',)






# Admin entreprise
@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):

    # =========================
    # AFFICHAGE LISTE
    # =========================
    list_display = (
        'logo_preview',
        'nom_entreprise',
        'secteur_activite',
        'taille',
        'email',
        'telephone',
        'date_creation'
    )

    # =========================
    # FILTRES
    # =========================
    list_filter = (
        'secteur_activite',
        'taille',
        'date_creation'
    )

    # =========================
    # RECHERCHE
    # =========================
    search_fields = (
        'nom_entreprise',
        'email',
        'adresse',
        'telephone'
    )

    # =========================
    # TRI
    # =========================
    ordering = ('-date_creation',)

    # =========================
    # PAGINATION
    # =========================
    list_per_page = 10

    # =========================
    # CHAMPS CLIQUABLES
    # =========================
    list_display_links = ('nom_entreprise',)

    # =========================
    # FORMULAIRE ORGANISÉ
    # =========================
    fieldsets = (

        ("Informations générales", {
            'fields': (
                'nom_entreprise',
                'secteur_activite',
                'taille'
            )
        }),

        ("Contact", {
            'fields': (
                'email',
                'telephone',
                'adresse'
            )
        }),

        ("Description", {
            'fields': (
                'description',
            )
        }),

        ("Média", {
            'fields': (
                'logo',
            )
        }),

        ("Dates", {
            'fields': (
                'date_creation',
            )
        }),
    )

    # =========================
    # CHAMPS EN LECTURE SEULE
    # =========================
    readonly_fields = ('date_creation',)

    # =========================
    # APERÇU LOGO
    # =========================
    def logo_preview(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" width="50" style="border-radius:50%;" />',
                obj.logo.url
            )
        return "Pas de logo"

    logo_preview.short_description = "Logo"
=======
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
>>>>>>> developpeur
