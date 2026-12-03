from django.contrib import admin

from .models import Enseignant


@admin.register(Enseignant)
class EnseignantAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom_complet', 'specialite', 'telephone')
    search_fields = ('matricule', 'user__first_name', 'user__last_name', 'specialite')
    autocomplete_fields = ('user',)
