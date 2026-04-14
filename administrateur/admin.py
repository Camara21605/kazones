# administrateur/admin.py

from django.contrib import admin
from .models import RetourVisiteur, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'nom', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('prenom', 'nom', 'email')
    ordering = ('nom',)


<<<<<<< HEAD

from .models import CandidatureOffre


@admin.register(CandidatureOffre)
class CandidatureOffreAdmin(admin.ModelAdmin):

    # ─────────────────────────────────────────────
    # AFFICHAGE DANS LA LISTE
    # ─────────────────────────────────────────────
    list_display = (
        'name',
        'email',
        'offre',
        'status',
        'replied',
        'date',
        'ville',
    )

    # ─────────────────────────────────────────────
    # FILTRES À DROITE
    # ─────────────────────────────────────────────
    list_filter = (
        'status',
        'replied',
        'date',
        'ville',
    )

    # ─────────────────────────────────────────────
    # BARRE DE RECHERCHE
    # ─────────────────────────────────────────────
    search_fields = (
        'name',
        'email',
        'offre',
        'phone',
        'ville',
    )

    # ─────────────────────────────────────────────
    # TRI PAR DÉFAUT
    # ─────────────────────────────────────────────
    ordering = ('-date',)

    # ─────────────────────────────────────────────
    # CHAMPS ÉDITABLES DIRECTEMENT
    # ─────────────────────────────────────────────
    list_editable = (
        'status',
        'replied',
    )

    # ─────────────────────────────────────────────
    # PAGINATION
    # ─────────────────────────────────────────────
    list_per_page = 20

    # ─────────────────────────────────────────────
    # ACTIONS ADMIN PERSONNALISÉES
    # ─────────────────────────────────────────────
    actions = ['mark_as_accepted', 'mark_as_rejected']

    def mark_as_accepted(self, request, queryset):
        queryset.update(status='accepted')
        self.message_user(request, "Candidatures acceptées avec succès.")

    mark_as_accepted.short_description = "Marquer comme acceptées"

    def mark_as_rejected(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, "Candidatures refusées.")

    mark_as_rejected.short_description = "Marquer comme refusées"




from .models import Offre
from django.utils.html import format_html


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):

    # ─────────────────────────────────────────────
    # AFFICHAGE LISTE
    # ─────────────────────────────────────────────
    list_display = (
        'titre',
        'entreprise',
        'localisation',
        'type_contrat',
        'colored_status',
        'date_limite',
        'date_creation',
    )

    # ─────────────────────────────────────────────
    # FILTRES
    # ─────────────────────────────────────────────
    list_filter = (
        'status',
        'type_contrat',
        'date_creation',
        'entreprise',
    )

    # ─────────────────────────────────────────────
    # RECHERCHE
    # ─────────────────────────────────────────────
    search_fields = (
        'titre',
        'entreprise__name',
        'localisation',
    )

    # ─────────────────────────────────────────────
    # TRI
    # ─────────────────────────────────────────────
    ordering = ('-date_creation',)

    # ─────────────────────────────────────────────
    # ÉDITION RAPIDE
    # ─────────────────────────────────────────────
    list_editable = (
        'type_contrat',
    )

    # ─────────────────────────────────────────────
    # PAGINATION
    # ─────────────────────────────────────────────
    list_per_page = 20

    # ─────────────────────────────────────────────
    # BADGE COULEUR STATUT 🔥
    # ─────────────────────────────────────────────
    def colored_status(self, obj):
        colors = {
            'active': 'green',
            'pending': 'orange',
            'closed': 'gray',
        }
        return format_html(
            '<strong style="color:{};">{}</strong>',
            colors.get(obj.status, 'black'),
            obj.get_status_display()
        )

    colored_status.short_description = "Statut"

    # ─────────────────────────────────────────────
    # FORMULAIRE ORGANISÉ
    # ─────────────────────────────────────────────
    fieldsets = (
        ("Informations générales", {
            'fields': ('titre', 'entreprise', 'localisation')
        }),
        ("Détails de l'offre", {
            'fields': ('type_contrat', 'salaire', 'date_limite')
        }),
        ("Contenu", {
            'fields': ('description', 'image')
        }),
        ("Statut", {
            'fields': ('status',)
        }),
    )

    # ─────────────────────────────────────────────
    # ACTIONS ADMIN
    # ─────────────────────────────────────────────
    actions = ['mark_active', 'mark_closed']

    def mark_active(self, request, queryset):
        queryset.update(status='active')
        self.message_user(request, "Offres activées avec succès.")

    mark_active.short_description = "Mettre en actif"

    def mark_closed(self, request, queryset):
        queryset.update(status='closed')
        self.message_user(request, "Offres clôturées.")

    mark_closed.short_description = "Clôturer les offres"
=======
@admin.register(RetourVisiteur)
class RetourVisiteurAdmin(admin.ModelAdmin):
    list_display = ("nom_complet", "fonction", "note", "statut", "date_creation")
    list_filter = ("statut", "note", "date_creation")
    search_fields = ("nom_complet", "email", "fonction", "commentaire")
    ordering = ("-date_creation",)
>>>>>>> developpeur
