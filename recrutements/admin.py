from django.contrib import admin
from .models import Entreprise


class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ('name', 'secteur', 'email', 'city', 'status', 'date')


admin.site.register(Entreprise, EntrepriseAdmin)

from django.contrib import admin
from .models import Candidature


@admin.register(Candidature)
class CandidatureAdmin(admin.ModelAdmin):

    list_display = (
        "nom_complet",
        "email",
        "recrutement",
        "status",
        "date_candidature",
    )

    search_fields = (
        "nom_complet",
        "email",
    )

    list_filter = (
        "status",
        "date_candidature",
    )