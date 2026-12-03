from django.contrib import admin

from .models import Etudiant


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom_complet', 'filiere', 'date_inscription')
    list_filter = ('filiere',)
    search_fields = ('matricule', 'user__first_name', 'user__last_name', 'user__email')
    autocomplete_fields = ('user',)
