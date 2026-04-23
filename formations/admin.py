# from django.contrib import admin

# from .models import (
#     CategorieFormation,
#     Formation,
#     InscriptionFormation,
#     ObjectifFormation,
#     ProgrammeFormation,
# )


# class ObjectifFormationInline(admin.TabularInline):
#     model = ObjectifFormation
#     extra = 1


# class ProgrammeFormationInline(admin.TabularInline):
#     model = ProgrammeFormation
#     extra = 1
#     ordering = ("ordre",)


# @admin.register(Formation)
# class FormationAdmin(admin.ModelAdmin):
#     list_display = ("titre", "categorie", "niveau", "modalite", "is_active", "date_creation")
#     list_filter = ("niveau", "modalite", "is_active", "date_creation")
#     search_fields = ("titre", "description")
#     prepopulated_fields = {"slug": ("titre",)}
#     date_hierarchy = "date_creation"
#     inlines = [ObjectifFormationInline, ProgrammeFormationInline]
#     ordering = ("-date_creation",)


# @admin.register(CategorieFormation)
# class CategorieFormationAdmin(admin.ModelAdmin):
#     list_display = ("nom", "slug")
#     search_fields = ("nom",)
#     prepopulated_fields = {"slug": ("nom",)}


# @admin.register(InscriptionFormation)
# class InscriptionFormationAdmin(admin.ModelAdmin):
#     list_display = (
#         "nom_complet",
#         "email",
#         "telephone",
#         "disponibilite",
#         "formation",
#         "date_inscription",
#     )
#     search_fields = ("nom_complet", "email", "telephone")
#     list_filter = ("formation", "disponibilite", "date_inscription")
#     readonly_fields = ("date_inscription",)
#     ordering = ("-date_inscription",)


# @admin.register(ObjectifFormation)
# class ObjectifFormationAdmin(admin.ModelAdmin):
#     list_display = ("formation", "contenu")


# @admin.register(ProgrammeFormation)
# class ProgrammeFormationAdmin(admin.ModelAdmin):
#     list_display = ("formation", "titre", "ordre")
#     ordering = ("ordre",)
