# administrateur/admin.py

from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'nom', 'email', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('prenom', 'nom', 'email')
    ordering = ('nom',)