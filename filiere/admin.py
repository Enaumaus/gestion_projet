from django.contrib import admin

from .models import Filiere


@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ('code', 'intitule', 'statut', 'date_creation')
    list_filter = ('statut',)
    search_fields = ('code', 'intitule')
