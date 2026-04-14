# administrateur/admin.py

from django.contrib import admin
from .models import RetourVisiteur, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'nom', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('prenom', 'nom', 'email')
    ordering = ('nom',)


@admin.register(RetourVisiteur)
class RetourVisiteurAdmin(admin.ModelAdmin):
    list_display = ("nom_complet", "fonction", "note", "statut", "date_creation")
    list_filter = ("statut", "note", "date_creation")
    search_fields = ("nom_complet", "email", "fonction", "commentaire")
    ordering = ("-date_creation",)
